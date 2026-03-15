import docker

def create_docker_container():
    try:
        client = docker.from_env()
        return client.containers.run("python:3.8", detach=True, stdin_open=True, tty=True)
    except:
        return None

def execute_code_in_docker(container, code):
    try:
        result = container.exec_run(f"/bin/sh -c '{code}'", stdout=True, stderr=True)
        return result.output.decode()
    except:
        return ""
