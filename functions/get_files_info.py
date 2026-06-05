def get_files_info(working_directory: str, directory: str = ".") -> str:
    import os

    working_directory = os.path.abspath(working_directory)
    target_directory = os.path.normpath(
        os.path.join(working_directory, directory))

    if os.path.commonpath([working_directory, target_directory]) != working_directory:
        raise ValueError("Directory is outside the working directory")

    if not os.path.isdir(target_directory):
        raise ValueError(f'Error: "{target_directory}" is not a directory')

    try:
        files_info = []
        for entry in os.listdir(target_directory):
            entry_path = os.path.join(target_directory, entry)
            if os.path.isfile(entry_path):
                size = os.path.getsize(entry_path)
                files_info.append(
                    f"{entry}: file_size={size} bytes, is_dir=False")
            elif os.path.isdir(entry_path):
                size = os.path.getsize(
                    entry_path) if os.path.exists(entry_path) else 0
                files_info.append(
                    f"{entry}: file_size={size} bytes, is_dir=True")
        return "\n".join(files_info)
    except Exception as e:
        return f"Error: {str(e)}"
