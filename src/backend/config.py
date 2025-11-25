from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    llm_endpoint: str = Field("http://localhost:8000/v1", env="LLM_ENDPOINT")
    model_name: str = Field("Qwen2.5-72B-Instruct", env="MODEL_NAME")
    db_url: str = Field("sqlite:///./data.db", env="DB_URL")
    model_cache_dir: Path = Field(Path("/data/projects/ai/huggingface/models"), env="MODEL_CACHE_DIR")
    output_dir: Path = Field(Path("./output"), env="OUTPUT_DIR")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    gpu_affinity: Optional[str] = Field(default=None, env="GPU_AFFINITY")
    mineru_root: Optional[Path] = Field(default=None, env="MINERU_ROOT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
