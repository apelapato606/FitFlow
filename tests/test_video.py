import struct
import unittest
from utils.video import video_duration_seconds, validate_video_duration


def make_test_mp4(seconds, version=0):
    flags=bytes([version,0,0,0])
    timescale=1000
    if version==0:
        payload=flags+struct.pack(">IIIII",0,0,timescale,int(seconds*timescale),0)
    else:
        payload=flags+struct.pack(">QQIQ",0,0,timescale,int(seconds*timescale))
    movie_header=struct.pack(">I4s",8+len(payload),b"mvhd")+payload
    return struct.pack(">I4s",8+len(movie_header),b"moov")+movie_header


class VideoTests(unittest.TestCase):
    def test_reads_mp4_movie_duration(self):
        self.assertEqual(video_duration_seconds(make_test_mp4(15)),15)
        self.assertEqual(video_duration_seconds(make_test_mp4(32.5,version=1)),32.5)

    def test_video_limit_is_45_seconds(self):
        self.assertIsNone(validate_video_duration(45))
        self.assertIsNotNone(validate_video_duration(45.1))
        with self.assertRaises(ValueError): video_duration_seconds(b"not a video")


if __name__ == "__main__": unittest.main()
