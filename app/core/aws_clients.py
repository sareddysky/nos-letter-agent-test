"""
boto3 client factory for every AWS service this app talks to directly:
bedrock-runtime (Converse API, for letter drafting -- Milestone 8),
bedrock-agent-runtime (Retrieve API against the Knowledge Base -- Milestone
7), and s3 (case-document export that feeds the Knowledge Base -- Milestone
6). No credentials are set here: boto3's default credential provider chain
handles that (env vars / ~/.aws/credentials / IAM role), exactly like the
AWS SDK for Java did in the Spring version.

Cached with lru_cache so each client is constructed once per process, not
once per request.
"""
from functools import lru_cache

import boto3

from app.core.config import get_settings


@lru_cache
def get_bedrock_runtime_client():
    settings = get_settings()
    return boto3.client("bedrock-runtime", region_name=settings.aws_region)


@lru_cache
def get_bedrock_agent_runtime_client():
    settings = get_settings()
    return boto3.client("bedrock-agent-runtime", region_name=settings.aws_region)


@lru_cache
def get_s3_client():
    settings = get_settings()
    return boto3.client("s3", region_name=settings.aws_region)
