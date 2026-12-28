"""The model sees public parameters only. Never dispatch by import or attribute name."""
from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class Topic(Input):
    topic: str = Field(default="DSA", min_length=1, max_length=120)


class Problems(Topic):
    module: str = Field(default="", max_length=60)
    difficulty: Literal["Easy","Medium","Hard","Any"] = "Any"
    count: int = Field(default=3, ge=1, le=5)
    status: Literal["solved","unsolved","all"] = "unsolved"


class Test(Topic):
    difficulty: Literal["Easy","Medium","Hard"] = "Easy"
    count: int = Field(default=5, ge=1, le=10)


class Schedule(Topic):
    days: int = Field(default=7, ge=1, le=60)
    minutes: int = Field(default=60, ge=10, le=300)


class Profile(Input):
    field: Literal["name","college","year","stream"]


class Progress(Input):
    field: Literal["overall","topics","modules","lessons","remaining","current","quiz","problems","xp","streak"]="overall"


@dataclass(frozen=True)
class Tool:
    schema: type[Input]
    description: str
    status: str
    permission: str = "authenticated:self"
    timeout: int = 50


TOOLS = {
    "get_topic_mastery":Tool(Topic,"Inspect assessed mastery and difficulty","Checking mastery..."),
    "get_daily_learning_plan":Tool(Input,"Find today's personalized work","Checking today's plan..."),
    "get_due_revisions":Tool(Input,"Find graded reviews due","Checking revisions..."),
    "recommend_next_topic":Tool(Input,"Choose the next unfinished lesson","Checking the roadmap..."),
    "analyze_learning_performance":Tool(Input,"Compare recorded performance","Checking trends..."),
    "recommend_problems":Tool(Problems,"Find matching course and practice tasks by topic and status","Finding practice problems…"),
    "generate_quiz":Tool(Test,"Start an interactive multiple choice quiz","Preparing your quiz…"),
    "review_code":Tool(Input,"Statically review the supplied code","Reviewing your code…"),
    "explain_error":Tool(Input,"Diagnose the supplied error or traceback","Checking the error…"),
    "create_study_plan":Tool(Schedule,"Draft a daily schedule for the remaining syllabus","Creating your study plan…"),
    "mock_interview":Tool(Test,"Start a practice interview, one question at a time","Preparing your interview…"),
    "analyze_weak_topics":Tool(Input,"Identify weaknesses from graded evidence","Checking assessment evidence…"),
    "get_user_profile":Tool(Profile,"Read one explicitly requested own profile field","Checking your profile…"),
    "get_learning_progress":Tool(Progress,"Check the student's own learning statistics","Checking your progress…"),
    "search_curriculum":Tool(Topic,"Retrieve verified lessons and educational references","Searching the curriculum…"),
    "find_visualizer":Tool(Topic,"Verify available algorithm visualizations","Checking visualizers…"),
}


def validate(name,args):
    if name not in TOOLS or not isinstance(args,dict):
        raise ValueError("Unsupported operation")
    if any(isinstance(v,bool) or isinstance(v,(dict,list)) for v in args.values()):
        raise ValueError("Invalid argument")
    return TOOLS[name].schema.model_validate(args)
