import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.db.models.functions import Lower, Trim


class User(AbstractUser):
    ai_memory_enabled = models.BooleanField(default=False)
    email = models.EmailField(unique=True)
    college = models.CharField(max_length=150, blank=True)
    year = models.CharField(max_length=50, blank=True)
    bio = models.TextField(blank=True, max_length=1000)
    avatar_url = models.URLField(blank=True, max_length=2048)
    handle = models.SlugField(max_length=150, unique=True, null=True, editable=False)
    headline = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=100, blank=True)
    degree = models.CharField(max_length=90, blank=True)
    branch = models.CharField(max_length=100, blank=True)
    graduation = models.PositiveSmallIntegerField(null=True, blank=True)
    roll = models.CharField(max_length=40, blank=True)
    phone = models.CharField(max_length=24, blank=True)
    birthday = models.DateField(null=True, blank=True)
    languages = models.JSONField(default=list, blank=True)
    skills = models.JSONField(default=list, blank=True)
    socials = models.JSONField(default=dict, blank=True)
    sections = models.JSONField(default=list, blank=True)
    published = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to="profiles/",blank=True)
    cover = models.ImageField(upload_to="profiles/",blank=True)
    framing = models.JSONField(default=dict,blank=True)
    pending = models.BooleanField(default=False)
    auth_version = models.PositiveIntegerField(default=0)

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(Lower(Trim("email")), name="api_user_normalized_email_unique")
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    @classmethod
    def for_email(cls, email):
        return cls.objects.alias(identity=Lower(Trim("email"))).filter(identity=email.strip().lower())


class OTPChallenge(models.Model):
    class Purpose(models.TextChoices):
        VERIFY = "EMAIL_VERIFICATION"
        RESET = "PASSWORD_RESET"
        CHANGE = "EMAIL_CHANGE"

    class Status(models.TextChoices):
        ACTIVE = "active"
        FAILED = "failed"
        LOCKED = "locked"
        SUPERSEDED = "superseded"
        EXPIRED = "expired"
        CONSUMED = "consumed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    email = models.EmailField(db_index=True)
    purpose = models.CharField(max_length=20, choices=Purpose.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    digest = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    last_sent_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    consumed_at = models.DateTimeField(null=True)
    reset_digest = models.CharField(max_length=64, blank=True)
    reset_expires = models.DateTimeField(null=True)
    reset_used = models.DateTimeField(null=True)
    # Legacy columns are cleared on completion and never applied to a user.
    signup_hash = models.CharField(max_length=128, blank=True)
    signup_name = models.CharField(max_length=60, blank=True)
    account_binding = models.CharField(max_length=64, blank=True)


class OTPWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    events = models.JSONField(default=list)


class Activity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    kind = models.CharField(max_length=20)
    key = models.CharField(max_length=100)
    data = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)


class Quiz(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    questions = models.JSONField()
    result = models.JSONField(null=True)

class Chapter(models.Model):
    module = models.SlugField(default="fundamentals")
    slug = models.SlugField()
    position = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    description = models.TextField()
    level = models.CharField(max_length=16)

    class Meta:
        ordering = ["position", "slug"]
        unique_together = [("module", "slug")]

    def __str__(self):
        return self.title


class Lesson(models.Model):
    chapter = models.ForeignKey(Chapter, related_name="lessons", on_delete=models.PROTECT)
    slug = models.SlugField(max_length=100)
    position = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=150)
    minutes = models.PositiveSmallIntegerField()
    content = models.JSONField()
    questions = models.JSONField()
    problems = models.JSONField()

    class Meta:
        ordering = ["position", "slug"]
        unique_together = [("chapter", "slug")]

    def __str__(self):
        return f"{self.chapter} / {self.title}"


class LessonProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.PROTECT)
    visited = models.DateTimeField(null=True)
    completed = models.BooleanField(default=False)
    bookmarked = models.BooleanField(default=False)
    best = models.PositiveSmallIntegerField(null=True)
    solved = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = [("user", "lesson")]


class AIConversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ai_conversations")
    title = models.CharField(max_length=120, default="New chat")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["user", "-updated"])]


class AIMessage(models.Model):
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=10, choices=[("user", "User"), ("assistant", "Assistant")])
    content = models.TextField(blank=True)
    status = models.CharField(max_length=12, default="complete", choices=[
        ("complete", "Complete"), ("pending", "Pending"), ("failed", "Failed"), ("stopped", "Stopped")])
    created = models.DateTimeField(auto_now_add=True)
    model = models.CharField(max_length=100, blank=True)
    usage = models.JSONField(default=dict)
    request_id = models.UUIDField(default=uuid.uuid4)
    prompt = models.ForeignKey("self", null=True, on_delete=models.CASCADE, related_name="responses")

    class Meta:
        indexes = [models.Index(fields=["conversation", "id"])]
        constraints = [models.UniqueConstraint(fields=["conversation", "request_id", "role"],
                                              name="unique_chat_turn")]


class AIUserMemory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ai_memories")
    category = models.CharField(max_length=32)
    value = models.CharField(max_length=100)
    source = models.CharField(max_length=16)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "category"], name="one_learning_preference")]


class AIConversationSummary(models.Model):
    conversation = models.OneToOneField(AIConversation, on_delete=models.CASCADE, related_name="summary")
    text = models.TextField()
    last_message_id = models.PositiveBigIntegerField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


class KnowledgeDocument(models.Model):
    source = models.CharField(max_length=512, unique=True)
    kind = models.CharField(max_length=20, db_index=True)
    title = models.TextField()
    module = models.CharField(max_length=64, blank=True, db_index=True)
    chapter = models.CharField(max_length=64, blank=True)
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True)
    route = models.CharField(max_length=512)
    content_hash = models.CharField(max_length=64)
    active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


class KnowledgeChunk(models.Model):
    document = models.ForeignKey(KnowledgeDocument, related_name="chunks", on_delete=models.CASCADE)
    position = models.PositiveIntegerField()
    text = models.TextField()
    kind = models.CharField(max_length=32)
    language = models.CharField(max_length=32, blank=True)
    difficulty = models.CharField(max_length=48, blank=True)
    embedding = ArrayField(models.FloatField(),size=384)
    embedding_model = models.CharField(max_length=160)
    dimensions = models.PositiveIntegerField()
    content_hash = models.CharField(max_length=64, db_index=True)
    version = models.CharField(max_length=32)
    metadata = models.JSONField(default=dict)
    search = SearchVectorField(null=True)
    active = models.BooleanField(default=True)

    class Meta:
        indexes = [GinIndex(fields=["search"]),models.Index(fields=["active","version","embedding_model"])]
        constraints = [
            models.UniqueConstraint(fields=["document","position"], name="knowledge_position"),
            models.CheckConstraint(condition=models.Q(dimensions=384,embedding__len=384),name="e5_dimension"),
        ]


class KnowledgeIndexRun(models.Model):
    started = models.DateTimeField(auto_now_add=True)
    finished = models.DateTimeField(null=True)
    status = models.CharField(max_length=16,db_index=True)
    processed = models.PositiveIntegerField(default=0)
    created = models.PositiveIntegerField(default=0)
    updated = models.PositiveIntegerField(default=0)
    skipped = models.PositiveIntegerField(default=0)
    error = models.TextField(blank=True)
    stats = models.JSONField(default=dict)


class AIMessageSource(models.Model):
    message = models.ForeignKey(AIMessage, related_name="sources", on_delete=models.CASCADE)
    document = models.ForeignKey(KnowledgeDocument,on_delete=models.PROTECT)
    title = models.TextField()
    route = models.CharField(max_length=512)
    label = models.CharField(max_length=10)
    version = models.CharField(max_length=64)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["message","label"],name="message_label"),
                       models.UniqueConstraint(fields=["message","document"],name="message_document")]


class ChatActivity(models.Model):
    """One versioned interactive card. Only explicitly saved plans may outlive a chat."""
    message = models.ForeignKey(AIMessage, related_name="cards", on_delete=models.CASCADE)
    kind = models.CharField(max_length=40)
    payload = models.JSONField()
    quiz = models.OneToOneField(Quiz, null=True, on_delete=models.CASCADE)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["message","kind"], name="one_card_per_tool")]


class StudyPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    card = models.OneToOneField(ChatActivity, null=True, on_delete=models.SET_NULL)
    payload = models.JSONField()
    version = models.PositiveIntegerField(default=1)


class CodeAnalysis(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    request_id = models.UUIDField()
    inputs = models.JSONField()
    result = models.JSONField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user","request_id"],name="analysis_request")]
        indexes = [models.Index(fields=["user","-id"])]


class DailyAssignment(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    day = models.DateField()
    tasks = models.JSONField()
    plan_id_used = models.PositiveBigIntegerField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user","day"],name="daily_assignment_user_day")]
