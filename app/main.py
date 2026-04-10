from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.lifespan import lifespan
from app.infrastructure.settings.config import settings
from app.presentation.routers.admin import admins
from app.presentation.routers.v1 import auth, mock, users


app = FastAPI(title="Authorization System", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Requested-With"],
)

app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(users.router, prefix=settings.API_PREFIX)
app.include_router(mock.router, prefix=settings.API_PREFIX)

app.include_router(admins.router)
