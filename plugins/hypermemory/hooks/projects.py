"""Which HyperMemory organization each project uses, in the per-user bindings file.

A user who belongs to several HyperMemory organizations chooses, once per
project, whose organization memory recall includes. The choice lives in
~/.config/hypermemory/projects.json, the same file and format the HyperMemory
CLI uses, so a project chosen in one is chosen in both:

    {"version": 1,
     "projects": {"/abs/project/root": {"organization_id": "<id or none>", "name": "<org name or empty>"}}}

A project is the git repository that encloses the working directory, keyed by
its main working tree so every worktree of one repository shares the choice (a
bare or submodule repository is keyed by its git directory), or the directory
itself outside git; symlinks are resolved in all cases. The file is validated
strictly on every read: a malformed file raises ProjectsFileError naming it,
never treated as empty.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

NO_ORGANIZATION = "none"
FORMAT_VERSION = 1
GIT_TIMEOUT = 2.0
_ROOT_KEYS = {"version", "projects"}
_BINDING_KEYS = {"organization_id", "name"}


class ProjectsFileError(Exception):
    """The bindings file or the project root could not be read."""


def bindings_path():
    """The per-user bindings file shared with the HyperMemory CLI."""
    return Path.home() / ".config" / "hypermemory" / "projects.json"


def project_root(cwd):
    """The project of the directory `cwd`: its git repository's main working tree, or `cwd` outside git."""
    start = Path(cwd).resolve()
    if not start.is_dir():
        raise ProjectsFileError(f"cannot find the project of {start}: not a directory")
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=start,
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT,
            check=False,
            env={**os.environ, "LC_ALL": "C"},
        )
    except FileNotFoundError:
        return start
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ProjectsFileError(f"cannot run git to find the project root of {start}: {exc}") from exc
    if result.returncode == 0 and result.stdout.strip():
        common = Path(result.stdout.strip()).resolve()
        return common.parent if common.name == ".git" else common
    if "not a git repository" in result.stderr:
        return start
    raise ProjectsFileError(
        f"git could not determine the project root of {start}: {result.stderr.strip() or f'exit {result.returncode}'}"
    )


def _invalid(path, problem):
    """The error for a bindings file that fails validation, telling the user how to recover."""
    return ProjectsFileError(f"{path} {problem}; fix it, or delete it so HyperMemory asks again")


def load_bindings():
    """Every project's binding as {root: {"organization_id", "name"}}; an absent file is none."""
    path = bindings_path()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except OSError as exc:
        raise _invalid(path, f"cannot be read ({exc.strerror or exc})") from exc
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise _invalid(path, f"is not valid JSON ({exc})") from exc
    if not isinstance(data, dict) or set(data) != _ROOT_KEYS:
        raise _invalid(path, 'must be a JSON object with exactly "version" and "projects"')
    if data["version"] != FORMAT_VERSION:
        raise _invalid(path, f"has version {data['version']!r}; this plugin reads version {FORMAT_VERSION}")
    if not isinstance(data["projects"], dict):
        raise _invalid(path, 'has a "projects" value that is not an object')
    for root, value in data["projects"].items():
        if not isinstance(root, str) or not Path(root).is_absolute():
            raise _invalid(path, f"has a project key that is not an absolute path: {root!r}")
        if not isinstance(value, dict) or set(value) != _BINDING_KEYS:
            raise _invalid(path, f'project {root!r} must be an object with exactly "organization_id" and "name"')
        organization_id, name = value["organization_id"], value["name"]
        if not isinstance(organization_id, str) or not organization_id.strip():
            raise _invalid(path, f"project {root!r} has an empty or non-string organization_id")
        if not isinstance(name, str):
            raise _invalid(path, f"project {root!r} has a non-string name")
        if organization_id == NO_ORGANIZATION and name:
            raise _invalid(path, f'project {root!r} is bound to "none" but names an organization ({name!r})')
    return data["projects"]


def binding_for(root):
    """The saved choice for the project at `root`, or None when it has none yet."""
    return load_bindings().get(str(root))


def bind(root, organization_id, name):
    """Save the project's choice: an organization id and its name, or NO_ORGANIZATION with an empty name."""
    if organization_id == NO_ORGANIZATION and name:
        raise ValueError('a project bound to "none" has no organization name')
    bindings = load_bindings()
    bindings[str(root)] = {"organization_id": organization_id, "name": name}
    document = {"version": FORMAT_VERSION, "projects": {key: bindings[key] for key in sorted(bindings)}}
    path = bindings_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".projects.", suffix=".json")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            out.write(json.dumps(document, indent=2) + "\n")
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise
