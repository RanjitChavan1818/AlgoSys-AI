"""Run learner Python in a bounded Monty process, with no host OS or file access."""
from pydantic_monty import Monty, MontyError

LIMITS = dict(max_feed_duration_secs=0.4, max_turn_duration_secs=0.4,
              max_memory=8_000_000, max_recursion_depth=150,
              max_suspensions=2000, max_total_sleep_secs=0)


def run_case(engine, code, stdin):
    inputs = iter(stdin.splitlines())
    chunks = []
    size = 0

    def read():
        try:
            return next(inputs)
        except StopIteration:
            raise EOFError("No more input") from None

    def write(stream, text):
        nonlocal size
        size += len(text)
        if size > 32000:
            raise ValueError("Output limit exceeded")
        if stream == "stdout":
            chunks.append(text)

    try:
        with engine.checkout(limits=LIMITS) as session:
            session.feed_run(code+"\nNone", external_lookup={"input":read}, print_callback=write)
        return {"stdout":"".join(chunks), "exitCode":0}
    except (MontyError, ValueError, TypeError, OverflowError) as exc:
        return {"stdout":str(exc)[:500], "exitCode":1}


def run_python(program, inputs):
    with Monty(max_processes=1,request_timeout=3) as engine:
        return [run_case(engine, program, stdin) for stdin in inputs]

