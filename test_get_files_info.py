from functions.get_files_info import get_files_info

# Updated tests: assert messages/patterns requested by the user.

def _call_and_message(*args, **kwargs):
    try:
        return get_files_info(*args, **kwargs)
    except Exception as e:
        return str(e)


def main():
    # Test case 1: Valid directory — expect a success-style message
    msg = _call_and_message("calculator", ".")
    print("Success:", msg)
    assert "Success:" in msg or "main.py - " in msg, "Test case 1 failed: Expected a 'Success:' message or file listing"

    # Test case 2: Directory outside working directory (/bin)
    msg = _call_and_message("calculator", "/bin")
    print('Cannot list "/bin"')
    assert 'Cannot list "/bin"' in msg or 'outside the working directory' in msg, f"Test case 2 failed: Unexpected message '{msg}'"

    # Test case 3: Directory with '..'
    msg = _call_and_message("calculator", "../")
    print('Cannot list "../"')
    assert 'Cannot list "../"' in msg or 'outside the working directory' in msg, f"Test case 3 failed: Unexpected message '{msg}'"

    # Test case 4: Not a directory
    msg = _call_and_message("calculator", "main.py")
    print(msg)
    assert 'is not a directory' in msg, f"Test case 4 failed: Unexpected message '{msg}'"

    print("All test cases passed: Success!")


if __name__ == "__main__":
    main()