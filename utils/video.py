"""Read MP4/QuickTime duration metadata without an API or JavaScript."""
import struct

MAX_CHEAT_VIDEO_SECONDS = 45.0


def _boxes(data, start, end):
    position = start
    while position + 8 <= end:
        size = struct.unpack_from(">I", data, position)[0]
        box_type = data[position + 4:position + 8]
        header_size = 8
        if size == 1:
            if position + 16 > end:
                raise ValueError("The video has incomplete MP4 metadata.")
            size = struct.unpack_from(">Q", data, position + 8)[0]
            header_size = 16
        elif size == 0:
            size = end - position
        if size < header_size or position + size > end:
            raise ValueError("The video has invalid MP4 metadata.")
        yield box_type, position, header_size, size
        position += size


def video_duration_seconds(data):
    """Return MP4/MOV duration from the movie-header (mvhd) box."""
    if not data:
        raise ValueError("The uploaded video is empty.")
    for kind, pos, header, size in _boxes(data, 0, len(data)):
        if kind != b"moov":
            continue
        for child_kind, child_pos, child_header, child_size in _boxes(data, pos + header, pos + size):
            if child_kind != b"mvhd":
                continue
            payload = child_pos + child_header
            version = data[payload]
            if version == 0:
                timescale_offset, duration_offset, duration_bytes = payload + 12, payload + 16, 4
            elif version == 1:
                timescale_offset, duration_offset, duration_bytes = payload + 20, payload + 24, 8
            else:
                raise ValueError("This video uses an unsupported MP4 header version.")
            if duration_offset + duration_bytes > child_pos + child_size:
                raise ValueError("The video duration metadata is incomplete.")
            timescale = struct.unpack_from(">I", data, timescale_offset)[0]
            duration = struct.unpack_from(">I" if duration_bytes == 4 else ">Q", data, duration_offset)[0]
            if timescale <= 0:
                raise ValueError("The video does not contain a valid duration.")
            return duration / timescale
    raise ValueError("Could not read the video duration. Upload an MP4 or MOV video.")


def validate_video_duration(seconds):
    if seconds <= 0:
        return "The video must be longer than zero seconds."
    if seconds > MAX_CHEAT_VIDEO_SECONDS:
        return "The reason video must be 45 seconds or shorter."
    return None
