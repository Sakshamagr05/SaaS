
import json

from services.profiling_service import FileProfilingService


def test_file_profiling():

    file_path = "tests/sample_data.csv"

    result = FileProfilingService.profile_file(
        file_path,
        sample_size=5
    )

    print(json.dumps(result, indent=4, default=str))


if __name__ == "__main__":
    test_file_profiling()
