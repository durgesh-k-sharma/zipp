import os
import subprocess
import tempfile
import uuid

class Sandbox:
    def __init__(self, repo_path: str, timeout_seconds: int = 180, memory_limit_mb: int = 512):
        self.repo_path = os.path.abspath(repo_path)
        self.timeout_seconds = timeout_seconds
        self.memory_limit_mb = memory_limit_mb
        self.container_name = f"rlm-sandbox-{uuid.uuid4().hex}"
        
        # Start a persistent python container that stays running
        # Mount the repository path read-only at /workspace/repo
        # We limit CPU and memory. No network access is set with --network none.
        cmd = [
            "docker", "run", "-d",
            "--name", self.container_name,
            "--network", "none",
            "--memory", f"{self.memory_limit_mb}m",
            "-v", f"{self.repo_path}:/workspace/repo:ro",
            "-w", "/workspace/repo",
            "python:3.12-slim",
            "sleep", "infinity"
        ]
        subprocess.run(cmd, check=True, capture_output=True)

    def execute_python(self, code: str) -> dict:
        # Write code to a local temp file, copy it into the container, and run it
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            temp_path = f.name
            
        try:
            # Copy python script to the container's temporary path
            subprocess.run(["docker", "cp", temp_path, f"{self.container_name}:/tmp/run.py"], check=True, capture_output=True)
            
            # Execute python inside the container
            res = subprocess.run(
                ["docker", "exec", self.container_name, "python3", "/tmp/run.py"],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds
            )
            return {
                "exit_code": res.returncode,
                "stdout": res.stdout,
                "stderr": res.stderr
            }
        except subprocess.TimeoutExpired as e:
            return {
                "exit_code": -1,
                "stdout": e.stdout or "",
                "stderr": "Timeout expired"
            }
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def run_command(self, cmd: str, args: list[str]) -> dict:
        allowlisted = {"git", "rg", "pytest", "npm", "cargo", "go", "tsc", "python3"}
        if cmd not in allowlisted:
            raise ValueError(f"Command '{cmd}' is not allowlisted")
            
        try:
            full_cmd = ["docker", "exec", self.container_name, cmd] + args
            res = subprocess.run(
                full_cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds
            )
            return {
                "exit_code": res.returncode,
                "stdout": res.stdout,
                "stderr": res.stderr
            }
        except subprocess.TimeoutExpired as e:
            return {
                "exit_code": -1,
                "stdout": e.stdout or "",
                "stderr": "Timeout expired"
            }

    def close(self):
        # Stop and remove the Docker container
        subprocess.run(["docker", "stop", "-t", "0", self.container_name], capture_output=True)
        subprocess.run(["docker", "rm", self.container_name], capture_output=True)


