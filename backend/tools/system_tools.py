import os
import subprocess
import json
from typing import Dict, Any, List, Optional
from pathlib import Path


class SystemTools:
    def __init__(self, allowed_dirs: List[str] = None):
        self.allowed_dirs = allowed_dirs or [
            os.getcwd(),
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Desktop")
        ]

    def _check_path_safety(self, path: str) -> bool:
        abs_path = os.path.abspath(path)
        return any(
            abs_path.startswith(allowed)
            for allowed in self.allowed_dirs
        )

    async def read_file(self, path: str, lines: int = None) -> Dict[str, Any]:
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }

        try:
            with open(path, 'r', encoding='utf-8') as f:
                if lines:
                    content = ''.join(f.readlines()[:lines])
                else:
                    content = f.read()

            return {
                "success": True,
                "content": content,
                "path": path,
                "size": os.path.getsize(path)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def write_file(
        self,
        path: str,
        content: str,
        append: bool = False
    ) -> Dict[str, Any]:
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }

        try:
            mode = 'a' if append else 'w'
            with open(path, mode, encoding='utf-8') as f:
                f.write(content)

            return {
                "success": True,
                "path": path,
                "bytes_written": len(content.encode('utf-8'))
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def list_directory(self, path: str = ".") -> Dict[str, Any]:
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }

        try:
            entries = []
            for entry in os.listdir(path):
                full_path = os.path.join(path, entry)
                stat = os.stat(full_path)
                entries.append({
                    "name": entry,
                    "type": "directory" if os.path.isdir(full_path) else "file",
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })

            return {
                "success": True,
                "path": path,
                "entries": entries
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def search_files(
        self,
        directory: str,
        pattern: str,
        file_types: List[str] = None
    ) -> Dict[str, Any]:
        if not self._check_path_safety(directory):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }

        try:
            matches = []
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if pattern.lower() in file.lower():
                        if file_types:
                            if any(file.endswith(ft) for ft in file_types):
                                matches.append(os.path.join(root, file))
                        else:
                            matches.append(os.path.join(root, file))

            return {
                "success": True,
                "matches": matches,
                "count": len(matches)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def run_command(
        self,
        command: str,
        cwd: str = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "命令执行超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def get_system_info(self) -> Dict[str, Any]:
        import platform
        import psutil

        return {
            "success": True,
            "system": {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "architecture": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            },
            "cpu": {
                "physical_cores": psutil.cpu_count(logical=False),
                "logical_cores": psutil.cpu_count(logical=True),
                "usage": psutil.cpu_percent(interval=1)
            },
            "memory": {
                "total": psutil.virtual_memory().total,
                "available": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent
            },
            "disk": {
                "total": psutil.disk_usage('/').total,
                "used": psutil.disk_usage('/').used,
                "free": psutil.disk_usage('/').free,
                "percent": psutil.disk_usage('/').percent
            }
        }

    async def list_processes(self, limit: int = 20) -> Dict[str, Any]:
        import psutil

        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)

        return {
            "success": True,
            "processes": processes[:limit]
        }

    async def web_search(self, query: str, limit: int = 5) -> Dict[str, Any]:
        return {
            "success": False,
            "error": "网络搜索功能待实现"
        }

    async def fetch_url(self, url: str) -> Dict[str, Any]:
        try:
            import httpx

            response = httpx.get(url, timeout=10)

            return {
                "success": True,
                "status_code": response.status_code,
                "content": response.text[:5000],
                "headers": dict(response.headers)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }