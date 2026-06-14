import os

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_path, directory))

        valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path
    except Exception as e:
        return f'Error: {e}'

    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory' 

    items: list[tuple[str,str,str]] = []

    try:
        with os.scandir(target_dir) as entries:
            for entry in entries:
                items.append(tuple([entry.name, entry.is_file(), entry.stat().st_size]))
    except Exception as e:
        return f'Error: {e}'

    ret: str = ""
    for item in items:
        ret += f"- {item[0]}: file_size={item[2]} bytes, is_dir={item[1]}\n"

    return ret
