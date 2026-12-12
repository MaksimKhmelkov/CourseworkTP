"""
Custom exception hierarchy for the Music Generator service.
Implements Lab 5 requirements: custom exception classes for error handling.
"""


class MusicException(Exception):
    """
    Base exception class for all music generator errors.
    All custom exceptions inherit from this class.
    """
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
    
    def __str__(self):
        return f"[MusicException] {self.message}"


class InvalidGenreException(MusicException):
    """
    Raised when an invalid or unsupported genre is requested.
    """
    
    def __init__(self, genre_name: str, available_genres: list = None):
        self.genre_name = genre_name
        self.available_genres = available_genres or []
        
        message = f"Genre '{genre_name}' is not supported."
        if self.available_genres:
            message += f" Available genres: {', '.join(self.available_genres)}"
        
        super().__init__(message)


class AudioGenerationException(MusicException):
    """
    Raised when an error occurs during audio synthesis.
    Examples: invalid frequency, invalid duration, sample rate errors.
    """
    
    def __init__(self, message: str, parameter: str = None, value: any = None):
        self.parameter = parameter
        self.value = value
        
        if parameter and value is not None:
            message = f"{message} (Parameter: {parameter} = {value})"
        
        super().__init__(message)


class FileWriteException(MusicException):
    """
    Raised when an error occurs while writing files to disk.
    Examples: permission denied, disk full, invalid path.
    """
    
    def __init__(self, file_path: str, reason: str = "Unknown error"):
        self.file_path = file_path
        self.reason = reason
        super().__init__(f"Failed to write file '{file_path}': {reason}")


class Mp3EncodingException(MusicException):
    """
    Raised when an error occurs during MP3 encoding process.
    Examples: invalid PCM data, encoding library errors.
    """
    
    def __init__(self, message: str, stage: str = None):
        self.stage = stage
        
        if stage:
            message = f"[{stage}] {message}"
        
        super().__init__(message)