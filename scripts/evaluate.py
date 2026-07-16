"""Deterministic quantitative evaluation for Unitree Go2 velocity policies.

Version 0.2 adds:
- steady-state tracking metrics
- moving-average response time and overshoot
- world-frame trajectory and heading metrics
- contact-conditioned foot slip metrics
- landing impact metrics
"""

from __future__ import annotations

import csv
import json
import math
import random
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import torch
import tyro

from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg, load_runner_cls
from mjlab.utils.torch import configure_torch_backends


@dataclass(frozen=True)
class EvalConfig:
    checkpoint_file: str
    task_id: str = "Unitree-Go2-Flat"
    scenario_name: str = "custom"
    output_root: str = "evaluation/go2_flat_nominal"
    device: str | None = None
    seed: int = 42

    # Nominal deterministic evaluation currently supports one environment.
    num_envs: int = 1
    episodes: int = 1
    episode_length_s: float = 2.0

    # Fixed body-frame command [vx, vy, wz].
    vx: float = 0.3
    vy: float = 0.0
    wz: float = 0.0

    # Metric definitions.
    steady_state_start_s: float = 1.0
    response_window_s: float = 0.5
    response_band_fraction: float = 0.10
    response_band_floor_linear: float = 0.03
    response_band_floor_angular: float = 0.03


def _mean(values: list[float]) -> float:
    return float(np.mean(values)) if values else float("nan")


def _rmse(values: list[float]) -> float:
    if not values:
        return float("nan")
    array = np.asarray(values, dtype=np.float64)
    return float(np.sqrt(np.mean(np.square(array))))


def _max(values: list[float]) -> float:
    return float(np.max(values)) if values else float("nan")


def _wrap_to_pi(value: float) -> float:
    return (value + math.pi) % (2.0 * math.pi) - math.pi


def _configure_nominal_evaluation(env_cfg: Any, cfg: EvalConfig) -> None:
    """Remove domain randomization and install one fixed velocity command."""
    if cfg.num_envs != 1:
        raise ValueError("Nominal evaluator currently requires --num-envs 1.")
    if cfg.episodes < 1:
        raise ValueError("--episodes must be at least 1.")
    if cfg.episode_length_s <= 0.0:
        raise ValueError("--episode-length-s must be positive.")
    if not 0.0 <= cfg.steady_state_start_s < cfg.episode_length_s:
        raise ValueError(
            "--steady-state-start-s must be >= 0 and smaller than "
            "--episode-length-s."
        )
    if cfg.response_window_s <= 0.0:
        raise ValueError("--response-window-s must be positive.")
    if cfg.response_band_fraction < 0.0:
        raise ValueError("--response-band-fraction must be non-negative.")

    env_cfg.scene.num_envs = cfg.num_envs
    env_cfg.episode_length_s = cfg.episode_length_s
    if hasattr(env_cfg, "seed"):
        env_cfg.seed = cfg.seed

    twist_cfg = env_cfg.commands["twist"]
    twist_cfg.heading_command = False
    twist_cfg.ranges.heading = None
    twist_cfg.rel_heading_envs = 0.0
    twist_cfg.rel_standing_envs = 0.0
    twist_cfg.init_velocity_prob = 0.0
    twist_cfg.ranges.lin_vel_x = (cfg.vx, cfg.vx)
    twist_cfg.ranges.lin_vel_y = (cfg.vy, cfg.vy)
    twist_cfg.ranges.ang_vel_z = (cfg.wz, cfg.wz)
    twist_cfg.debug_vis = False

    # play=True still retains startup/reset randomization. Remove it for the
    # nominal deterministic baseline.
    for event_name in (
        "push_robot",
        "foot_friction",
        "encoder_bias",
        "base_com",
        "randomize_terrain",
    ):
        env_cfg.events.pop(event_name, None)

    # Fix initial world pose and velocity.
    reset_base = env_cfg.events.get("reset_base")
    if reset_base is None:
        raise KeyError("Expected reset event 'reset_base' was not found.")
    reset_base.params["pose_range"] = {
        "x": (0.0, 0.0),
        "y": (0.0, 0.0),
        "yaw": (0.0, 0.0),
        "z": (0.0, 0.0),
    }
    reset_base.params["velocity_range"] = {}


def _tracking_metrics(
    rows: list[dict[str, float | int | bool]],
    *,
    actual_key: str,
    command_key: str,
    prefix: str,
) -> dict[str, float]:
    errors = [
        float(row[actual_key]) - float(row[command_key])
        for row in rows
    ]
    return {
        f"{prefix}_mean": _mean([float(row[actual_key]) for row in rows]),
        f"{prefix}_bias": _mean(errors),
        f"{prefix}_mae": _mean([abs(value) for value in errors]),
        f"{prefix}_rmse": _rmse(errors),
    }


def _moving_average_response_time(
    rows: list[dict[str, float | int | bool]],
    *,
    actual_key: str,
    command: float,
    step_dt: float,
    window_s: float,
    band_fraction: float,
    band_floor: float,
) -> float:
    """First moving-average window whose mean enters the command tolerance."""
    if abs(command) < 1e-9:
        return float("nan")

    window_steps = max(1, math.ceil(window_s / step_dt))
    tolerance = max(abs(command) * band_fraction, band_floor)
    values = np.asarray(
        [float(row[actual_key]) for row in rows],
        dtype=np.float64,
    )
    if values.size < window_steps:
        return float("nan")

    kernel = np.ones(window_steps, dtype=np.float64) / window_steps
    moving_mean = np.convolve(values, kernel, mode="valid")
    indices = np.nonzero(np.abs(moving_mean - command) <= tolerance)[0]
    if indices.size == 0:
        return float("nan")
    return float(indices[0] * step_dt)


def _overshoot(
    rows: list[dict[str, float | int | bool]],
    *,
    actual_key: str,
    command: float,
) -> tuple[float, float]:
    if abs(command) < 1e-9:
        return float("nan"), float("nan")

    values = [float(row[actual_key]) for row in rows]
    if command > 0.0:
        amount = max(0.0, max(values) - command)
    else:
        amount = max(0.0, command - min(values))
    return amount, amount / abs(command)


def _trajectory_metrics(
    rows: list[dict[str, float | int | bool]],
    *,
    cmd_vx: float,
    cmd_vy: float,
) -> dict[str, float]:
    if not rows:
        return {}

    xs = np.asarray([float(row["world_x"]) for row in rows], dtype=np.float64)
    ys = np.asarray([float(row["world_y"]) for row in rows], dtype=np.float64)
    headings = np.asarray(
        [float(row["heading_w_rad"]) for row in rows],
        dtype=np.float64,
    )

    dx_steps = np.diff(xs)
    dy_steps = np.diff(ys)
    path_length = float(np.sum(np.hypot(dx_steps, dy_steps)))

    dx = float(xs[-1] - xs[0])
    dy = float(ys[-1] - ys[0])
    net_displacement = math.hypot(dx, dy)
    straightness = (
        net_displacement / path_length
        if path_length > 1e-12
        else float("nan")
    )

    heading_change = 0.0
    for previous, current in zip(headings[:-1], headings[1:]):
        heading_change += _wrap_to_pi(float(current - previous))

    planar_command_norm = math.hypot(cmd_vx, cmd_vy)
    if planar_command_norm > 1e-9:
        ux = cmd_vx / planar_command_norm
        uy = cmd_vy / planar_command_norm
        along_track = dx * ux + dy * uy
        lateral_drift = -dx * uy + dy * ux
    else:
        along_track = float("nan")
        lateral_drift = net_displacement

    return {
        "world_dx_m": dx,
        "world_dy_m": dy,
        "net_displacement_m": net_displacement,
        "path_length_m": path_length,
        "path_straightness": straightness,
        "along_track_displacement_m": along_track,
        "lateral_drift_m": lateral_drift,
        "heading_change_unwrapped_rad": heading_change,
    }


def _episode_summary(
    *,
    cfg: EvalConfig,
    episode_index: int,
    rows: list[dict[str, float | int | bool]],
    duration_s: float,
    step_dt: float,
    terminated: bool,
    time_out: bool,
    fell_over: bool,
    illegal_contact: bool,
) -> dict[str, float | int | bool]:
    steady_rows = [
        row for row in rows
        if float(row["time_s"]) >= cfg.steady_state_start_s
    ]

    summary: dict[str, float | int | bool] = {
        "episode": episode_index,
        "num_samples": len(rows),
        "duration_s": duration_s,
        "success": bool(time_out and not terminated),
        "terminated": terminated,
        "time_out": time_out,
        "fell_over": fell_over,
        "illegal_contact": illegal_contact,
        "steady_state_start_s": cfg.steady_state_start_s,
    }

    for prefix, actual_key, command_key in (
        ("vx", "actual_vx", "cmd_vx"),
        ("vy", "actual_vy", "cmd_vy"),
        ("wz", "actual_wz", "cmd_wz"),
    ):
        summary.update(
            _tracking_metrics(
                rows,
                actual_key=actual_key,
                command_key=command_key,
                prefix=prefix,
            )
        )
        summary.update(
            _tracking_metrics(
                steady_rows,
                actual_key=actual_key,
                command_key=command_key,
                prefix=f"{prefix}_steady",
            )
        )

    for prefix, actual_key, command, band_floor in (
        (
            "vx",
            "actual_vx",
            cfg.vx,
            cfg.response_band_floor_linear,
        ),
        (
            "vy",
            "actual_vy",
            cfg.vy,
            cfg.response_band_floor_linear,
        ),
        (
            "wz",
            "actual_wz",
            cfg.wz,
            cfg.response_band_floor_angular,
        ),
    ):
        summary[f"{prefix}_response_time_s"] = _moving_average_response_time(
            rows,
            actual_key=actual_key,
            command=command,
            step_dt=step_dt,
            window_s=cfg.response_window_s,
            band_fraction=cfg.response_band_fraction,
            band_floor=band_floor,
        )
        overshoot_amount, overshoot_ratio = _overshoot(
            rows,
            actual_key=actual_key,
            command=command,
        )
        summary[f"{prefix}_overshoot"] = overshoot_amount
        summary[f"{prefix}_overshoot_ratio"] = overshoot_ratio

    summary.update(
        {
            "tilt_rms_rad": _rmse(
                [float(row["tilt_rad"]) for row in rows]
            ),
            "tilt_max_rad": _max(
                [float(row["tilt_rad"]) for row in rows]
            ),
            "roll_pitch_ang_vel_rms": _rmse(
                [
                    math.hypot(
                        float(row["actual_wx"]),
                        float(row["actual_wy"]),
                    )
                    for row in rows
                ]
            ),
            "joint_acc_rms_mean": _mean(
                [float(row["joint_acc_rms"]) for row in rows]
            ),
            "action_delta_rms_mean": _mean(
                [float(row["action_delta_rms"]) for row in rows]
            ),
            "action_rate_rms_per_s_mean": _mean(
                [float(row["action_rate_rms_per_s"]) for row in rows]
            ),
            "reward_mean": _mean(
                [float(row["reward"]) for row in rows]
            ),
            "contact_fraction_mean": _mean(
                [float(row["contact_fraction"]) for row in rows]
            ),
            "foot_site_speed_contact_mean_mps": _mean(
                [
                    float(row["foot_site_speed_contact_mean_mps"])
                    for row in rows
                    if not math.isnan(
                        float(row["foot_site_speed_contact_mean_mps"])
                    )
                ]
            ),
            "foot_site_speed_contact_max_mps": _max(
                [
                    float(row["foot_site_speed_contact_max_mps"])
                    for row in rows
                    if not math.isnan(
                        float(row["foot_site_speed_contact_max_mps"])
                    )
                ]
            ),
            "landing_count": int(
                sum(int(row["landing_count_step"]) for row in rows)
            ),
            "landing_impact_force_mean_n": _mean(
                [
                    float(row["landing_impact_force_mean_n"])
                    for row in rows
                    if int(row["landing_count_step"]) > 0
                ]
            ),
            "landing_impact_force_max_n": _max(
                [
                    float(row["landing_impact_force_max_n"])
                    for row in rows
                    if int(row["landing_count_step"]) > 0
                ]
            ),
        }
    )
    summary.update(
        _trajectory_metrics(
            rows,
            cmd_vx=cfg.vx,
            cmd_vy=cfg.vy,
        )
    )
    return summary


def _aggregate_summary(
    *,
    cfg: EvalConfig,
    checkpoint: Path,
    device: str,
    episode_rows: list[dict[str, float | int | bool]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "version": "0.2.1",
        "task_id": cfg.task_id,
        "scenario_name": cfg.scenario_name,
        "checkpoint": str(checkpoint),
        "device": device,
        "fixed_command": {
            "vx": cfg.vx,
            "vy": cfg.vy,
            "wz": cfg.wz,
        },
        "num_episodes": len(episode_rows),
        "success_rate": _mean(
            [1.0 if bool(row["success"]) else 0.0 for row in episode_rows]
        ),
        "termination_rate": _mean(
            [1.0 if bool(row["terminated"]) else 0.0 for row in episode_rows]
        ),
        "timeout_rate": _mean(
            [1.0 if bool(row["time_out"]) else 0.0 for row in episode_rows]
        ),
        "fell_over_rate": _mean(
            [1.0 if bool(row["fell_over"]) else 0.0 for row in episode_rows]
        ),
        "illegal_contact_rate": _mean(
            [
                1.0 if bool(row["illegal_contact"]) else 0.0
                for row in episode_rows
            ]
        ),
    }

    excluded = {
        "episode",
        "num_samples",
        "success",
        "terminated",
        "time_out",
        "fell_over",
        "illegal_contact",
    }
    if episode_rows:
        for key, value in episode_rows[0].items():
            if key in excluded or isinstance(value, bool):
                continue
            if not isinstance(value, (int, float)):
                continue
            values = [
                float(row[key])
                for row in episode_rows
                if not math.isnan(float(row[key]))
            ]
            summary[f"{key}_mean"] = _mean(values)

    return summary


def run(cfg: EvalConfig) -> None:
    configure_torch_backends()

    checkpoint = Path(cfg.checkpoint_file).expanduser().resolve()
    if not checkpoint.is_file():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint}")

    device = cfg.device or ("cuda:0" if torch.cuda.is_available() else "cpu")

    random.seed(cfg.seed)
    np.random.seed(cfg.seed)
    torch.manual_seed(cfg.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(cfg.seed)

    # Populate task registry.
    import mjlab.tasks  # noqa: F401
    import src.tasks  # noqa: F401

    env_cfg = load_env_cfg(cfg.task_id, play=True)
    agent_cfg = load_rl_cfg(cfg.task_id)
    _configure_nominal_evaluation(env_cfg, cfg)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_scenario = cfg.scenario_name.replace(" ", "_").replace("/", "_")
    run_name = (
        f"{timestamp}_{safe_scenario}"
        f"_vx{cfg.vx:+.2f}_vy{cfg.vy:+.2f}_wz{cfg.wz:+.2f}"
        f"_seed{cfg.seed}"
    )
    output_dir = Path(cfg.output_root).expanduser().resolve() / run_name
    output_dir.mkdir(parents=True, exist_ok=False)

    raw_env: ManagerBasedRlEnv | None = None
    vec_env: RslRlVecEnvWrapper | None = None

    try:
        raw_env = ManagerBasedRlEnv(cfg=env_cfg, device=device, render_mode=None)
        vec_env = RslRlVecEnvWrapper(
            raw_env,
            clip_actions=getattr(agent_cfg, "clip_actions", None),
        )

        runner_cls = load_runner_cls(cfg.task_id) or MjlabOnPolicyRunner
        runner = runner_cls(vec_env, asdict(agent_cfg), device=device)
        runner.load(
            str(checkpoint),
            load_cfg={"actor": True},
            strict=True,
            map_location=device,
        )
        policy = runner.get_inference_policy(device=device)

        obs, _ = vec_env.reset()
        robot = raw_env.scene["robot"]
        feet_contact = raw_env.scene["feet_ground_contact"]
        command_term = raw_env.command_manager.get_term("twist")

        # ContactSensor arrays follow compiled model order:
        # FL, FR, RL, RR. Resolve sites in exactly the same order so that
        # contact masks, contact forces and site velocities remain aligned.
        sensor_foot_names = ["FL", "FR", "RL", "RR"]
        foot_site_ids, foot_site_names = robot.find_sites(
            sensor_foot_names,
            preserve_order=True,
        )
        foot_site_ids = list(foot_site_ids)
        foot_site_names = list(foot_site_names)

        if foot_site_names != sensor_foot_names:
            raise RuntimeError(
                "Unexpected foot site resolution: "
                f"expected={sensor_foot_names}, "
                f"actual={foot_site_names}, ids={foot_site_ids}"
            )

        desired_command = torch.tensor(
            [cfg.vx, cfg.vy, cfg.wz],
            dtype=torch.float32,
            device=raw_env.device,
        )
        command_term.vel_command_b[:] = desired_command

        step_rows: list[dict[str, float | int | bool]] = []
        episode_rows: list[dict[str, float | int | bool]] = []
        current_episode_rows: list[dict[str, float | int | bool]] = []

        episode_index = 0
        episode_step = 0
        global_step = 0
        previous_action: torch.Tensor | None = None

        nominal_steps_per_episode = math.ceil(
            cfg.episode_length_s / raw_env.step_dt
        )
        max_total_steps = cfg.episodes * nominal_steps_per_episode * 4

        print(f"[INFO] evaluator version: 0.2.1")
        print(f"[INFO] device: {device}")
        print(f"[INFO] checkpoint: {checkpoint}")
        print(f"[INFO] output: {output_dir}")
        print(f"[INFO] foot site names: {foot_site_names}")
        print(f"[INFO] foot site ids: {foot_site_ids}")
        print(
            "[INFO] fixed command: "
            f"vx={cfg.vx:.3f}, vy={cfg.vy:.3f}, wz={cfg.wz:.3f}"
        )
        print(
            f"[INFO] step_dt={raw_env.step_dt:.6f}s, "
            f"episode_length={cfg.episode_length_s:.3f}s, "
            f"steady_state_start={cfg.steady_state_start_s:.3f}s"
        )

        while episode_index < cfg.episodes:
            if global_step >= max_total_steps:
                raise RuntimeError(
                    "Safety step limit reached before collecting all episodes."
                )

            command_term.vel_command_b[:] = desired_command

            with torch.inference_mode():
                actions = policy(obs)

            lin_vel_b = robot.data.root_link_lin_vel_b[0].detach()
            ang_vel_b = robot.data.root_link_ang_vel_b[0].detach()
            gravity_b = robot.data.projected_gravity_b[0].detach()
            root_pos_w = robot.data.root_link_pos_w[0].detach()
            heading_w = robot.data.heading_w[0].detach()
            joint_acc = robot.data.joint_acc[0].detach()

            foot_vel_xy = robot.data.site_lin_vel_w[
                0, foot_site_ids, :2
            ].detach()
            contact_mask = (
                feet_contact.data.current_contact_time[0] > 0.0
            )
            force = feet_contact.data.force
            if force is None:
                raise RuntimeError(
                    "feet_ground_contact does not provide force data."
                )
            force_magnitude = torch.norm(force[0], dim=-1)

            foot_speed_xy = torch.norm(foot_vel_xy, dim=-1)
            contact_count = int(contact_mask.sum().item())
            if contact_count > 0:
                contact_speeds = foot_speed_xy[contact_mask]
                slip_mean = float(contact_speeds.mean().item())
                slip_max = float(contact_speeds.max().item())
            else:
                slip_mean = float("nan")
                slip_max = float("nan")

            if episode_step > 0:
                first_contact = feet_contact.compute_first_contact(
                    dt=raw_env.step_dt
                )[0]
            else:
                # Do not count initial feet already resting on the ground as
                # landing events.
                first_contact = torch.zeros_like(contact_mask)

            landing_count_step = int(first_contact.sum().item())
            if landing_count_step > 0:
                landing_forces = force_magnitude[first_contact]
                landing_impact_mean = float(landing_forces.mean().item())
                landing_impact_max = float(landing_forces.max().item())
            else:
                landing_impact_mean = float("nan")
                landing_impact_max = float("nan")

            # Upright projected gravity is approximately [0, 0, -1].
            tilt_rad = torch.acos(torch.clamp(-gravity_b[2], -1.0, 1.0))

            if previous_action is None:
                action_delta_rms = torch.zeros((), device=actions.device)
            else:
                action_delta_rms = torch.sqrt(
                    torch.mean(torch.square(actions[0] - previous_action))
                )
            action_rate_rms_per_s = action_delta_rms / raw_env.step_dt

            # The environment auto-resets done envs inside step(). Therefore
            # state is sampled immediately before applying each action, while
            # termination flags describe the transition caused by that action.
            next_obs, reward, dones, _ = vec_env.step(actions)

            terminated = bool(raw_env.reset_terminated[0].item())
            time_out = bool(raw_env.reset_time_outs[0].item())
            fell_over = bool(
                raw_env.termination_manager.get_term("fell_over")[0].item()
            )
            illegal_contact = bool(
                raw_env.termination_manager.get_term("illegal_contact")[0].item()
            )
            done = bool(dones[0].item())

            row: dict[str, float | int | bool] = {
                "episode": episode_index,
                "episode_step": episode_step,
                "global_step": global_step,
                "time_s": episode_step * raw_env.step_dt,
                "cmd_vx": cfg.vx,
                "cmd_vy": cfg.vy,
                "cmd_wz": cfg.wz,
                "actual_vx": float(lin_vel_b[0].item()),
                "actual_vy": float(lin_vel_b[1].item()),
                "actual_vz": float(lin_vel_b[2].item()),
                "actual_wx": float(ang_vel_b[0].item()),
                "actual_wy": float(ang_vel_b[1].item()),
                "actual_wz": float(ang_vel_b[2].item()),
                "world_x": float(root_pos_w[0].item()),
                "world_y": float(root_pos_w[1].item()),
                "world_z": float(root_pos_w[2].item()),
                "heading_w_rad": float(heading_w.item()),
                "gravity_x": float(gravity_b[0].item()),
                "gravity_y": float(gravity_b[1].item()),
                "gravity_z": float(gravity_b[2].item()),
                "tilt_rad": float(tilt_rad.item()),
                "joint_acc_rms": float(
                    torch.sqrt(torch.mean(torch.square(joint_acc))).item()
                ),
                "action_rms": float(
                    torch.sqrt(torch.mean(torch.square(actions[0]))).item()
                ),
                "action_delta_rms": float(action_delta_rms.item()),
                "action_rate_rms_per_s": float(
                    action_rate_rms_per_s.item()
                ),
                "contact_count": contact_count,
                "contact_fraction": contact_count / 4.0,
                "foot_site_speed_contact_mean_mps": slip_mean,
                "foot_site_speed_contact_max_mps": slip_max,
                "landing_count_step": landing_count_step,
                "landing_impact_force_mean_n": landing_impact_mean,
                "landing_impact_force_max_n": landing_impact_max,
                "reward": float(reward[0].item()),
                "done_after_action": done,
                "terminated_after_action": terminated,
                "time_out_after_action": time_out,
                "fell_over_after_action": fell_over,
                "illegal_contact_after_action": illegal_contact,
            }
            step_rows.append(row)
            current_episode_rows.append(row)

            previous_action = actions[0].detach().clone()
            obs = next_obs
            global_step += 1
            episode_step += 1

            if done:
                duration_s = episode_step * raw_env.step_dt
                episode_summary = _episode_summary(
                    cfg=cfg,
                    episode_index=episode_index,
                    rows=current_episode_rows,
                    duration_s=duration_s,
                    step_dt=raw_env.step_dt,
                    terminated=terminated,
                    time_out=time_out,
                    fell_over=fell_over,
                    illegal_contact=illegal_contact,
                )
                episode_rows.append(episode_summary)

                print(
                    f"[EPISODE {episode_index}] duration={duration_s:.3f}s "
                    f"terminated={terminated} timeout={time_out} "
                    f"fell_over={fell_over} illegal_contact={illegal_contact} "
                    f"vx_steady_mae="
                    f"{float(episode_summary['vx_steady_mae']):.6f}"
                )

                episode_index += 1
                episode_step = 0
                current_episode_rows = []
                previous_action = None
                command_term.vel_command_b[:] = desired_command

        step_csv = output_dir / "steps.csv"
        episode_csv = output_dir / "episodes.csv"
        summary_json = output_dir / "summary.json"
        config_json = output_dir / "config.json"

        with step_csv.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(step_rows[0].keys()))
            writer.writeheader()
            writer.writerows(step_rows)

        with episode_csv.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=list(episode_rows[0].keys()),
            )
            writer.writeheader()
            writer.writerows(episode_rows)

        summary = _aggregate_summary(
            cfg=cfg,
            checkpoint=checkpoint,
            device=device,
            episode_rows=episode_rows,
        )

        config_json.write_text(
            json.dumps(asdict(cfg), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        summary_json.write_text(
            json.dumps(
                summary,
                ensure_ascii=False,
                indent=2,
                allow_nan=True,
            )
            + "\n",
            encoding="utf-8",
        )

        print("[INFO] Evaluation completed.")
        print(f"[INFO] steps CSV: {step_csv}")
        print(f"[INFO] episodes CSV: {episode_csv}")
        print(f"[INFO] summary JSON: {summary_json}")
        print(
            json.dumps(
                summary,
                ensure_ascii=False,
                indent=2,
                allow_nan=True,
            )
        )

    finally:
        if vec_env is not None:
            vec_env.close()
        elif raw_env is not None:
            raw_env.close()


def main() -> None:
    cfg = tyro.cli(EvalConfig)
    run(cfg)


if __name__ == "__main__":
    main()
