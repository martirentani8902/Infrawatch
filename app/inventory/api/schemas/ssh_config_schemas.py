from pydantic import BaseModel, Field, ConfigDict

class SSHConfigSchema(BaseModel):
    enabled: bool = False
    port: int = Field(default=22,ge=1,le=65535)
    user: str = "infrawatch"

class SSHConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    enabled: bool
    port: int
    user: str