# Ubuntu 26.04 Verified Environment

## Hardware

- CPU: Intel Core i7-12700H
- Memory: 32 GiB
- GPU: NVIDIA GeForce RTX 3070 Laptop GPU
- GPU memory: 7.63 GiB

## Operating System

- OS: Ubuntu 26.04 LTS
- Kernel: Linux 7.0.0-27-generic
- Architecture: x86_64
- Window system: Wayland

## Toolchain

- Python: 3.11.15
- GCC/G++: 15.2.0
- CMake: 4.2.3
- Git: 2.53.0
- NVIDIA driver: 595.71.05
- Driver CUDA compatibility: 13.2

## Verified Python Packages

| Package | Version |
|---|---:|
| torch | 2.13.0+cu130 |
| mjlab | 1.2.0 |
| mujoco | 3.5.0 |
| mujoco-warp | 3.5.0 |
| warp-lang | 1.12.0 |
| scipy | 1.17.1 |

## Compatibility Fixes

### MuJoCo API mismatch

The initial installation selected mujoco 3.10.0 together with
mujoco-warp 3.5.0.

mujoco-warp 3.5.0 expected the older
mjtEnableBit.mjENBL_MULTICCD API, which was unavailable in MuJoCo
3.10.0.

Resolution:

    python -m pip install "mujoco==3.5.0"

### Warp API mismatch

The initial installation selected warp-lang 1.15.0.

mjlab 1.2.0 accesses warp.context.runtime, but that public interface
was unavailable in Warp 1.15.0.

Resolution:

    python -m pip install --no-deps "warp-lang==1.12.0"

### Missing SciPy dependency

The terrain module required scipy.interpolate, but SciPy was not
installed automatically.

Resolution:

    python -m pip install "scipy==1.17.1"

### W&B login requirement

Training initially stopped because no W&B API key was configured.

For local validation, W&B was disabled for the current command by
setting WANDB_MODE=disabled.

## Verified Smoke Test

Task:

    Unitree-Go2-Flat

Configuration:

- Number of environments: 8
- PPO iterations: 1
- Device: cuda:0
- Physics step: 0.005 s
- Environment step: 0.02 s
- Actor observation dimension: 47
- Critic observation dimension: 74
- Action dimension: 12

Result:

- Training exit code: 0
- GPU physics simulation completed
- PPO update completed
- Checkpoint saved
- ONNX policy exported

Generated artifacts:

- model_0.pt
- policy.onnx
- params/env.yaml
- params/agent.yaml
- TensorBoard event log
