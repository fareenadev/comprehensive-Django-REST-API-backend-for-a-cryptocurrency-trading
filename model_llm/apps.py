from django.apps import AppConfig


class ModelLlmConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'model_llm'
    verbose_name = 'LLM Models'
