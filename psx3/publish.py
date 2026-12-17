"""Build the requested tables, report and figures from a completed score journal."""
from .analyze import run as analyze
from .browse import render as render_viewer
from .catalog import REPORT
from .fetch import OUT
from .report import render
from .tables import artifacts
from .transport import output
from .visual import build


def publish():
    data = analyze(OUT)
    artifacts(OUT, data)
    build(OUT)
    render_viewer(OUT, data)
    with output(REPORT) as handle:
        handle.write(render(data, OUT).encode())


if __name__ == "__main__":
    publish()
