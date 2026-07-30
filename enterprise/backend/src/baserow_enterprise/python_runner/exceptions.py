class PythonRunnerError(Exception):
    pass


class PythonRunnerImproperlyConfigured(PythonRunnerError):
    pass


class PythonRunnerExecutionError(PythonRunnerError):
    pass


class PythonRunnerResultError(PythonRunnerError):
    pass
