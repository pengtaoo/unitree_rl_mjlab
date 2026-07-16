from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING

import torch

from mjlab.tasks.velocity.mdp.velocity_command import (
  UniformVelocityCommand,
  UniformVelocityCommandCfg,
)
from mjlab.utils.lab_api.math import quat_apply

if TYPE_CHECKING:
  from mjlab.envs.manager_based_rl_env import ManagerBasedRlEnv


def _sample_piecewise_uniform_around_zero(
  random_unit: torch.Tensor,
  lower: float,
  upper: float,
  negative_probability: float,
) -> torch.Tensor:
  """Map U(0, 1) to a two-piece uniform distribution around zero.

  The output distribution is:

    U(lower, 0) with probability negative_probability;
    U(0, upper) with probability 1 - negative_probability.

  Only one random value is consumed for each output sample. This preserves
  the number of random draws used by the original uniform vx sampler.
  """
  if not lower < 0.0 < upper:
    raise ValueError(
      "Sign-balanced longitudinal sampling requires "
      f"lower < 0 < upper, but received ({lower}, {upper})."
    )

  if not 0.0 < negative_probability < 1.0:
    raise ValueError(
      "negative_probability must be strictly between 0 and 1, "
      f"but received {negative_probability}."
    )

  negative_values = lower + (
    random_unit / negative_probability
  ) * (0.0 - lower)

  positive_values = (
    (random_unit - negative_probability)
    / (1.0 - negative_probability)
  ) * upper

  return torch.where(
    random_unit < negative_probability,
    negative_values,
    positive_values,
  )


class SignBalancedVelocityCommand(UniformVelocityCommand):
  """Uniform velocity command with configurable vx sign probability."""

  cfg: SignBalancedVelocityCommandCfg

  def _resample_command(self, env_ids: torch.Tensor) -> None:
    r = torch.empty(len(env_ids), device=self.device)

    lower, upper = self.cfg.ranges.lin_vel_x
    random_unit = r.uniform_(0.0, 1.0)

    self.vel_command_b[env_ids, 0] = _sample_piecewise_uniform_around_zero(
      random_unit=random_unit,
      lower=float(lower),
      upper=float(upper),
      negative_probability=self.cfg.negative_lin_vel_x_probability,
    )

    # Keep all remaining sampling logic and random-draw order identical
    # to mjlab 1.2.0 UniformVelocityCommand.
    self.vel_command_b[env_ids, 1] = r.uniform_(
      *self.cfg.ranges.lin_vel_y
    )
    self.vel_command_b[env_ids, 2] = r.uniform_(
      *self.cfg.ranges.ang_vel_z
    )

    if self.cfg.heading_command:
      assert self.cfg.ranges.heading is not None
      self.heading_target[env_ids] = r.uniform_(
        *self.cfg.ranges.heading
      )
      self.is_heading_env[env_ids] = (
        r.uniform_(0.0, 1.0) <= self.cfg.rel_heading_envs
      )

    self.is_standing_env[env_ids] = (
      r.uniform_(0.0, 1.0) <= self.cfg.rel_standing_envs
    )

    init_vel_mask = (
      r.uniform_(0.0, 1.0) < self.cfg.init_velocity_prob
    )
    init_vel_env_ids = env_ids[init_vel_mask]

    if len(init_vel_env_ids) > 0:
      root_pos = self.robot.data.root_link_pos_w[init_vel_env_ids]
      root_quat = self.robot.data.root_link_quat_w[init_vel_env_ids]

      lin_vel_b = self.robot.data.root_link_lin_vel_b[
        init_vel_env_ids
      ]
      lin_vel_b[:, :2] = self.vel_command_b[
        init_vel_env_ids, :2
      ]
      root_lin_vel_w = quat_apply(root_quat, lin_vel_b)

      root_ang_vel_b = self.robot.data.root_link_ang_vel_b[
        init_vel_env_ids
      ]
      root_ang_vel_b[:, 2] = self.vel_command_b[
        init_vel_env_ids, 2
      ]

      root_state = torch.cat(
        [
          root_pos,
          root_quat,
          root_lin_vel_w,
          root_ang_vel_b,
        ],
        dim=-1,
      )

      self.robot.write_root_state_to_sim(
        root_state,
        init_vel_env_ids,
      )


@dataclass(kw_only=True)
class SignBalancedVelocityCommandCfg(UniformVelocityCommandCfg):
  """Configuration for sign-balanced longitudinal velocity sampling."""

  negative_lin_vel_x_probability: float = 0.5

  @classmethod
  def from_uniform(
    cls,
    cfg: UniformVelocityCommandCfg,
    *,
    negative_lin_vel_x_probability: float,
  ) -> SignBalancedVelocityCommandCfg:
    """Create an isolated shallow-equivalent config from a uniform config."""
    values = {
      item.name: deepcopy(getattr(cfg, item.name))
      for item in fields(cfg)
      if item.init
    }

    return cls(
      **values,
      negative_lin_vel_x_probability=(
        negative_lin_vel_x_probability
      ),
    )

  def build(
    self,
    env: ManagerBasedRlEnv,
  ) -> SignBalancedVelocityCommand:
    return SignBalancedVelocityCommand(self, env)

  def __post_init__(self) -> None:
    super().__post_init__()

    if not 0.0 < self.negative_lin_vel_x_probability < 1.0:
      raise ValueError(
        "negative_lin_vel_x_probability must be strictly "
        "between 0 and 1."
      )
