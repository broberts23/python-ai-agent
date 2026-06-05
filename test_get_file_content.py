from functions.get_file_content import get_file_content


def main():
    # 1) lorem.txt — do not print full contents, only length and truncated flag
    result = get_file_content("calculator", "lorem.txt")
    print(f"lorem.txt length: {len(result)}")
    print(f"lorem.txt truncated: {'truncated' in result}")

    # 2) main.py — smaller file, print concise info
    result_main = get_file_content("calculator", "main.py")
    if result_main.startswith("Error:"):
        print(f"main.py: {result_main}")
    else:
        print(f"main.py length: {len(result_main)}")
        print(result_main)

    # 3) pkg/calculator.py
    result_pkg = get_file_content("calculator", "pkg/calculator.py")
    if result_pkg.startswith("Error:"):
        print(f"pkg/calculator.py: {result_pkg}")
    else:
        print(f"pkg/calculator.py length: {len(result_pkg)}")
        print(result_pkg)

    # 4) /bin/cat — should be an error (outside working directory)
    result_bin = get_file_content("calculator", "/bin/cat")
    print(f"/bin/cat: {result_bin}")

    # 5) pkg/does_not_exist.py — should be an error
    result_missing = get_file_content("calculator", "pkg/does_not_exist.py")
    print(f"pkg/does_not_exist.py: {result_missing}")


if __name__ == "__main__":
    main()
