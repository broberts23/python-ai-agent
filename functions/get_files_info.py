def get_files_info(working_directory: str, directory: str = ".") -> str:
    import os
    # implementing the get_files_info function. First we need to validate that the path to the directory is inside the working_directory
    # Use os.path.abspath() to get the absolute path of the working_directory
    working_directory = os.path.abspath(working_directory)
    
    # Construct the full path to the target directory by calling os.path.join() with the absolute working_directory and the directory argument. 
    # To protect against shenanigans, also make sure to call os.path.normpath() on the combined path. This will handle things like "..", 
    # turning the path into its true form.
    target_directory = os.path.normpath(os.path.join(working_directory, directory))
    
    # check if target_dir falls within the absolute working_directory path. 
    # The safest way of doing this is to use os.path.commonpath(), which finds the longest sub-path shared by two paths
    if os.path.commonpath([working_directory, target_directory]) != working_directory:
        raise ValueError("Directory is outside the working directory")
        
    # if the directory argument is not a directory, again, return an error string:
    if not os.path.isdir(target_directory):
        raise ValueError(f'Error: "{target_directory}" is not a directory') 
    
    # If the target directory is valid, return a success string:
    # If any errors are raised by the standard library functions that you call, catch them and instead return a string describing the error. 
    # You may find it convenient to put everything in this function in a try/except block. When returning an error string, always prefix it with Error:.
    try:
        files_info = []
        for entry in os.listdir(target_directory):
            entry_path = os.path.join(target_directory, entry)
            if os.path.isfile(entry_path):
                size = os.path.getsize(entry_path)
                files_info.append(f"{entry} - {size} bytes")
        return "\n".join(files_info)
    except Exception as e:
        return f"Error: {str(e)}"