"""Private profile objects. Only Django consumes signed URLs after authorization."""
import re
from functools import cached_property
from http.client import HTTPSConnection
from urllib.parse import urlsplit

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage


def owned(name, uid, kind):
    prefix = "profile-images" if kind == "avatar" else "cover-images"
    return bool(re.fullmatch(rf"{prefix}/{int(uid)}/[0-9a-f]{{32}}\.webp", name))


def read_url(url):
    parts = urlsplit(url)
    conn = HTTPSConnection(parts.hostname, timeout=10)
    try:
        conn.request("GET", parts.path + ("?" + parts.query if parts.query else ""))
        response = conn.getresponse()
        return response.status, response.read(8 * 1024 * 1024 + 1)
    finally:
        conn.close()


class NeonStorage(Storage):
    @cached_property
    def client(self):
        import boto3
        from botocore.config import Config
        return boto3.session.Session().client(
            "s3", endpoint_url=settings.AWS_ENDPOINT_URL_S3, region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID, aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            config=Config(signature_version="s3v4", s3={"addressing_style": "path"},
                          request_checksum_calculation="when_required", response_checksum_validation="when_required",
                          connect_timeout=4, read_timeout=10, retries={"total_max_attempts": 1}))

    def params(self, name):
        if not re.fullmatch(r"(profile|cover)-images/[0-9]+/[0-9a-f]{32}\.webp", name):
            raise ValueError("Invalid private media path")
        return {"Bucket": settings.AWS_STORAGE_BUCKET_NAME, "Key": name}

    def _save(self, name, content):
        self.client.put_object(**self.params(name), Body=content.read(), ContentType="image/webp")
        return name

    def exists(self, name):
        from botocore.exceptions import ClientError
        try:
            self.client.head_object(**self.params(name))
            return True
        except ClientError as exc:
            if exc.response["ResponseMetadata"]["HTTPStatusCode"] == 404:
                return False
            raise

    def url(self, name, expire=60):
        return self.client.generate_presigned_url("get_object", Params=self.params(name), ExpiresIn=expire)

    def _open(self, name, mode="rb"):
        for _ in range(2):
            status, body = read_url(self.url(name))
            if status != 403:
                break
        if status == 404:
            raise FileNotFoundError()
        if status != 200 or len(body) > 8 * 1024 * 1024:
            raise OSError("Private media unavailable")
        return ContentFile(body, name=name)

    def delete(self, name):
        self.client.delete_object(**self.params(name))
