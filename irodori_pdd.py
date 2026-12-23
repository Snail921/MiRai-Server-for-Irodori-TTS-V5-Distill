# Adapted from DeNA model card; see LICENSE-PDD.txt.
import math
import os

import irodori_tts.checkpoint
import irodori_tts.generation
import torch

MODEL = os.getenv("MIRAI_IRODORI_HF_CHECKPOINT", "dena-ai/Irodori-TTS-v5-Small-PDD-4step").strip()
MODELS = {f"dena-ai/Irodori-TTS-v5-Small-PDD-{n}step": n for n in (4, 2)}
if MODEL not in MODELS:
    raise ValueError(f"Unsupported V5 PDD model: {MODEL}")
STEPS = MODELS[MODEL]
REVISIONS = {
    4: "a18e2a2f21398e3b870af86110804d551a6d216c",
    2: "13233a00063cfd5fd7b8252fcc9a489771fba70e",
}
REVISION = REVISIONS[STEPS]


class PDDModel(irodori_tts.checkpoint.TextToLatentRFDiT):
    """Holds one velocity head per sampling step in the output layer."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        out = self.out_proj
        self.out_proj = torch.nn.Linear(out.in_features, STEPS * out.out_features)


def pdd_schedule(steps):
    """The cosine time grid used in training, from noise (t=1) to data (t=0)."""
    grid = torch.cos(torch.arange(129, dtype=torch.float64) * math.pi / 256)
    grid[0], grid[-1] = 1.0, 0.0
    return grid.float()[:: 128 // steps]


@torch.inference_mode()
def sample_pdd(model, conditions, latent_mask, *, initial_noise, use_context_kv_cache=True, **_):
    """Guidance is distilled into the weights, so each step is one conditional forward pass."""
    x = initial_noise.float()
    context = model.project_context(conditions) if use_context_kv_cache else None
    times = pdd_schedule(STEPS).to(x.device)
    for i in range(STEPS):
        t = times[i].expand(x.shape[0]).to(model.dtype)
        out = model.velocity(x.to(model.dtype), t, conditions, latent_mask, context_kv=context)
        velocity = out.reshape(*x.shape[:2], STEPS, x.shape[2])[:, :, i].float()
        x = x + (times[i + 1] - times[i]) * velocity
    return x.to(model.dtype)


# The runtime builds the model and samples through these names, so replace them before loading
irodori_tts.checkpoint.TextToLatentRFDiT = PDDModel
irodori_tts.generation.sample_euler_rf_cfg = sample_pdd
