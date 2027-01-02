# crawlrover

A remotely operated rover for preliminary inspection of residential crawl spaces. An operator
drives it from a laptop over live video while a lightweight vision model flags possible problems,
starting with water stains, for a person to review. It does not replace a professional inspector.

**Status:** early skeleton. Driving and arm control work end to end against a simulated rover.
Video, storage, model inference and real motor and servo drivers are not built yet.

## Try it

Requires [uv](https://docs.astral.sh/uv/). Run each service in its own terminal:

```sh
uv run crawlrover-rover   # rover daemon, port 8001
uv run crawlrover-hub     # operator hub, port 8000
```

Then open <http://127.0.0.1:8000>.

Both services listen only on the local machine by default. To run the daemon on a rover, start it
with `--host 0.0.0.0` and point the hub at it with `--rover-url http://<rover>:8001`. There is no
authentication yet, so use a trusted network only.

## Layout

| Path | Runs on | Purpose |
|---|---|---|
| `src/crawlrover/rover` | Raspberry Pi 5 or Jetson | Motion and arm control; later video |
| `src/crawlrover/hub` | Laptop | Web interface; later storage and inference |
| `src/crawlrover/pipelines` | Laptop | Evaluation metrics; later fine-tuning and analysis |
| `src/crawlrover/protocol.py` | Both | Messages and speed limits |

See [architecture](docs/architecture.md), [arm design](https://weiboz0.github.io/crawlrover/arm-design.html),
[arm build guide](docs/arm-build-guide.md), [useful extras](docs/extras.md), [roadmap](docs/roadmap.md) and
[AI contributions](docs/ai-contributions.md).

## Development

```sh
uv run pytest              # tests
uv run ruff format         # format code
bash scripts/ci-local.sh   # everything CI checks; run before merging
```

Changes follow the [development workflow](docs/development-workflow.md): a numbered plan, two
independent reviews and a pull request. Project rules are in [AGENTS.md](AGENTS.md).

## Safety and privacy

- The rover stops by itself if drive commands stop arriving for 0.5 s. This does not replace the
  physical power switch.
- The arm holds its position if commands stop for 0.5 s. It refuses moves that would hit the rover or
  ground, but it cannot see pipes, joists or other obstacles.
- Never commit footage of real homes, datasets or model weights. Keep them in `data/` and
  `models/`, which git ignores.

## License

[MIT](LICENSE)
