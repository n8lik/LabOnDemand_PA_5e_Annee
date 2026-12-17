from os import environ as environ

import requests as requests
from fastapi import APIRouter as APIRouter, FastAPI as FastAPI, Request as Request, status as status
from fastapi.responses import JSONResponse as JSONResponse
from pydantic import BaseModel as BaseModel, Field as Field
