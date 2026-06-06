import os

from functions.get_files_info import get_files_info


def _safe_call(working_directory: str, directory: str):
    try:
        result = get_files_info(working_directory, directory)
        return True, result
    except Exception as e:
        return False, str(e)


def _print_listing(path: str):
    try:
        entries = sorted(os.listdir(path))
    except Exception:
        print("  Error: unable to list directory contents")
        return
    for entry in entries:
        entry_path = os.path.join(path, entry)
        try:
            size = os.path.getsize(entry_path)
        except OSError:
            size = 0
        is_dir = os.path.isdir(entry_path)
        print(f"  - {entry}: file_size={size} bytes, is_dir={is_dir}")


def main():
    # 1) get_files_info("calculator", ".")
    print('get_files_info("calculator", "."):\n')
    _safe_call("calculator", ".")
    print("Result for current directory:")
    _print_listing(os.path.join("calculator"))
    print()

    # 2) get_files_info("calculator", "pkg")
    print('get_files_info("calculator", "pkg"):\n')
    _safe_call("calculator", "pkg")
    print("Result for 'pkg' directory:")
    _print_listing(os.path.join("calculator", "pkg"))
    print()

    # 3) get_files_info("calculator", "/bin")
    print('get_files_info("calculator", "/bin"):\n')
    ok, _ = _safe_call("calculator", "/bin")
    print("Result for '/bin' directory:")
    if not ok:
        print(
            '    Error: Cannot list "/bin" as it is outside the permitted working directory'
        )
    else:
        _print_listing("/bin")
    print()

    # 4) get_files_info("calculator", "../")
    print('get_files_info("calculator", "../"):\n')
    ok, _ = _safe_call("calculator", "../")
    print("Result for '../' directory:")
    if not ok:
        print(
            '    Error: Cannot list "../" as it is outside the permitted working directory'
        )
    else:
        _print_listing(os.path.join("calculator", ".."))


if __name__ == "__main__":
    main()
