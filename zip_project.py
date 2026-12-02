import os
import zipfile
import datetime

def zip_project(output_filename=None):
    """
    Zips the current directory, excluding common ignore patterns.
    """
    if not output_filename:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"location_aware_ai_{timestamp}.zip"

    # Files/Dirs to exclude
    EXCLUDE_DIRS = {
        'node_modules', '.git', 'venv', '__pycache__', 
        '.vscode', '.idea', 'dist', 'build', 'coverage',
        '.next', '.nuxt', 'target', 'bin', 'obj'
    }
    EXCLUDE_FILES = {
        '.DS_Store', 'Thumbs.db', output_filename
    }
    
    # Extensions to exclude (optional)
    EXCLUDE_EXTS = {'.pyc', '.pyo', '.pyd', '.log'}

    cwd = os.getcwd()
    print(f"Zipping project from: {cwd}")
    print(f"Output file: {output_filename}")

    try:
        with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(cwd):
                # Filter directories in-place
                dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
                
                for file in files:
                    if file in EXCLUDE_FILES:
                        continue
                    
                    _, ext = os.path.splitext(file)
                    if ext in EXCLUDE_EXTS:
                        continue
                        
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, cwd)
                    
                    try:
                        zipf.write(file_path, arcname)
                        # print(f"Added: {arcname}") # Too vague for large projects
                    except Exception as e:
                        print(f"Failed to add {arcname}: {e}")
                        
        print(f"✅ Project successfully zipped to: {output_filename}")
        print(f"Size: {os.path.getsize(output_filename) / (1024*1024):.2f} MB")
        return output_filename

    except Exception as e:
        print(f"❌ Error zipping project: {e}")
        return None

if __name__ == "__main__":
    zip_project()
