import os


c = get_config()

HUB_DATA_DIR = "/srv/jupyterhub-data"
WORK_DIR = "/home/jovyan/work"

c.JupyterHub.bind_url = "http://0.0.0.0:8000"
c.JupyterHub.default_url = "/hub/spawn"
c.JupyterHub.db_url = f"sqlite:///{HUB_DATA_DIR}/jupyterhub.sqlite"
c.JupyterHub.cookie_secret_file = f"{HUB_DATA_DIR}/jupyterhub_cookie_secret"

c.JupyterHub.authenticator_class = "jupyterhub.auth.DummyAuthenticator"
c.JupyterHub.spawner_class = "jupyterhub.spawner.SimpleLocalProcessSpawner"
c.Authenticator.allow_all = True
c.Authenticator.allowed_users = {"admin"}
c.DummyAuthenticator.password = "admin"
c.ConfigurableHTTPProxy.check_running_interval = 15

c.Spawner.default_url = "/lab"
c.Spawner.notebook_dir = WORK_DIR
c.Spawner.start_timeout = 120
c.Spawner.http_timeout = 120
c.Spawner.environment = {
    "POSTGRES_HOST": os.getenv("POSTGRES_HOST", "postgres"),
    "POSTGRES_PORT": os.getenv("POSTGRES_PORT", "5432"),
    "POSTGRES_DB": os.getenv("POSTGRES_DB", "oil_analytics"),
    "POSTGRES_USER": os.getenv("POSTGRES_USER", "admin"),
    "POSTGRES_PASSWORD": os.getenv("POSTGRES_PASSWORD", "admin"),
    "MINIO_ENDPOINT": os.getenv("MINIO_ENDPOINT", "http://minio:9000"),
    "MINIO_ACCESS_KEY": os.getenv("MINIO_ACCESS_KEY", "admin"),
    "MINIO_SECRET_KEY": os.getenv("MINIO_SECRET_KEY", "adminadmin"),
    "MINIO_BUCKET": os.getenv("MINIO_BUCKET", "oil-lake"),
}
