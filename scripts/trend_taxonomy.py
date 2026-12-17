"""Shared keyword-to-theme taxonomy for ICLR trend reports."""

from collections.abc import Iterable


def normalize_keywords(value: object) -> list[str]:
    items = value.split(";") if isinstance(value, str) else value
    if not isinstance(items, Iterable):
        return []
    normalized = (
        item.strip().lower() for item in items if isinstance(item, str)
    )
    return list(dict.fromkeys(keyword for keyword in normalized if len(keyword) > 1))


TREND_GROUPS = {
    "LLM_General": {
        "label": "LLM (General)",
        "keywords": [
            "large language model", "large language models", "llm", "llms",
            "language model", "language models", "language modeling",
        ],
    },
    "Reasoning_CoT": {
        "label": "Reasoning / CoT / Test-Time Scaling",
        "keywords": [
            "reasoning", "chain-of-thought", "cot", "test-time compute",
            "test-time scaling", "inference-time", "self-reflection", "step-by-step",
        ],
    },
    "Reinforcement_Learning": {
        "label": "Reinforcement Learning & RLHF",
        "keywords": [
            "reinforcement learning", "rl", "rlhf", "ppo", "reward",
            "preference", "preference learning", "preference alignment",
            "offline reinforcement learning", "offline rl", "imitation learning",
        ],
    },
    "Diffusion_Flow": {
        "label": "Diffusion & Flow Models",
        "keywords": [
            "diffusion", "diffusion model", "diffusion models", "flow matching",
            "rectified flow", "consistency model", "denoising", "score-based",
            "discrete diffusion",
        ],
    },
    "Multimodal_VLM": {
        "label": "Multimodal / Vision-Language",
        "keywords": [
            "multimodal", "vision-language", "vlm", "vision-language model",
            "vision-language models", "vision language model",
            "vision language models", "visual question answering", "image-text",
            "cross-modal", "multimodal reasoning",
        ],
    },
    "Alignment_Safety": {
        "label": "Alignment / Safety",
        "keywords": [
            "alignment", "safety", "ai safety", "jailbreak", "red teaming",
            "robustness", "adversarial", "backdoor", "fairness", "bias",
            "guardrail", "machine unlearning", "privacy auditing",
        ],
    },
    "Efficient_Inference": {
        "label": "Efficient Training & Inference",
        "keywords": [
            "efficient", "efficiency", "compression", "pruning", "quantization",
            "distillation", "knowledge distillation", "sparse", "sparsity", "moe",
            "mixture-of-experts", "low-rank", "lora", "parameter-efficient",
            "speculative decoding", "inference efficiency", "training efficiency",
        ],
    },
    "Interpretability": {
        "label": "Interpretability",
        "keywords": [
            "interpretability", "mechanistic interpretability", "explainability",
            "explainable", "attribution",
        ],
    },
    "Agents_ToolUse": {
        "label": "Agents / Tool Use",
        "keywords": [
            "agent", "agents", "multi-agent", "tool use", "tool-using",
            "tool learning", "agentic", "llm agent", "llm agents",
        ],
    },
    "WorldModels_Video": {
        "label": "World Models / Video Generation",
        "keywords": [
            "world model", "world models", "video generation", "video prediction",
            "video", "dynamics", "latent dynamics",
        ],
    },
    "Robotics_Embodied": {
        "label": "Robotics / Embodied AI",
        "keywords": [
            "robotics", "robot", "robot learning", "embodied", "embodied ai",
            "manipulation", "vision-language-action", "vla",
            "autonomous driving",
        ],
    },
    "TimeSeries_Forecasting": {
        "label": "Time Series / Dynamical Systems",
        "keywords": [
            "time series", "time series forecasting", "forecasting",
            "dynamical systems",
        ],
    },
    "3D_Spatial": {
        "label": "3D / Spatial / Rendering",
        "keywords": [
            "3d", "nerf", "3d gaussian splatting", "gaussian splatting",
            "point cloud", "3d reconstruction", "neural rendering", "spatial",
        ],
    },
    "Graph_Learning": {
        "label": "Graph Learning",
        "keywords": [
            "graph neural network", "graph neural networks", "gnn",
            "graph transformer",
        ],
    },
    "Privacy_Federated": {
        "label": "Privacy / Federated Learning",
        "keywords": [
            "privacy", "differential privacy", "federated learning", "federated",
        ],
    },
    "Scientific_ML": {
        "label": "Scientific ML / AI4Science",
        "keywords": [
            "protein", "drug", "ai for science", "physics-informed",
            "pde", "climate", "materials science",
        ],
    },
}
