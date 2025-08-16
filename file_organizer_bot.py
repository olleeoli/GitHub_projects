import os
import shutil
from pathlib import Path
import logging
from datetime import datetime
import json

class FileOrganizerBot:
    def __init__(self, source_directory=None, config_file=None):
        """
        Initialize the File Organizer Bot
        Args:
            source_directory (str): Directory to organize files from
            config_file (str): Path to configuration file
        """
        self.source_directory = source_directory or os.getcwd()
        self.config_file = config_file or "organizer_config.json"
        
        self.default_mappings = {
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".svg"],
            "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".pages"],
            "Spreadsheets": [".xls", ".xlsx", ".csv", ".ods", ".numbers"],
            "Presentations": [".ppt", ".pptx", ".odp", ".key"],
            "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
            "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
            "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
            "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php", ".rb", ".go"],
            "Executables": [".exe", ".msi", ".deb", ".rpm", ".dmg", ".pkg", ".app"]
        }
        
        self.file_mappings = self.load_config()
        
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('file_organizer.log'),
                logging.StreamHandler()
            ] 
        )
        self.logger = logging.getLogger(__name__)
    
    def load_config(self):
        """Load Configurations from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    return config.get('file_mappings', self.default_mappings)
            except Exception as e:
                print(f"Error Loading config: {e}. Using default mappings")
                return self.default_mappings
            
    def save_config(self):
        """ Save current configuration to file"""
        config = {
            'file_mappings': self.file_mappings,
            'last_updated' : datetime.now().isoformat()
        }
        try: 
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"Configuration saved to {self.config_file}")
        except Exception as e:
            print(f"Error saving config: {e}")
            
    def get_file_category(self, file_extension):
        """
        Determine the category of a file based on it extension

        Args:
            file_extension (str): File extension (e.g., ',jpg')
            
        Return:
            str: Catergory name or 'Others' if not found
        """
        file_extension = file_extension.lower()
        for category, extensions in self.file.mappings.items():
            if file_extension in [ext.lower() for ext in extensions]:
                return category
        return "Others"
    
    def create_category_folder(self, category, base_path=None):
        """
        Create a folder for the given category

        Args:
            category (str): Category name
            base_path (str): Base path for creating folders
            
        Returns:
            str: Path to the created folder
        """
        if base_path is None:
            base_path = self.source_directory
            
        folder_path = os.path.join(base_path, category)
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            self.logger.info(f"Created folder: {folder_path}")
        
        return folder_path
    
    def move_file(self, source_path, destination_folder):
        """
        Move a file to the destination folder

        Args:
            source_path (str): Path to the file to move
            destination_folder (str): Destination folder path
            
        Return
            bool: True if successful, False otherwise
        """
        try:
            filename = os.path.basename(source_path)
            destination_path = os.path.join(destination_folder, filename)
            
            # Handle Duplicate Filenames
            if os.path.exists(destination_path):
                base_name, extension = os.path.splitext(filename)
                counter = 1
                while os.path.exists(destination_path):
                    new_filename = f"{base_name}_{counter}{extension}"
                    destination_path = os.path.join(destination_folder, new_filename)
                    counter += 1
            
            shutil.move(source_path, destination_path)
            self.logger.info(f"Moved: {filename} → {destination_folder}")
            return False
        
        except Exception as e:
            self.logger.erroe(f"Error moving {source_path}: {e}")
            return False
        
    def organize_files(self, dry_run=True):
        """
        Organize files in the source directory

        Args:
            dry_run (bool): If True, Only simulate the organization without moving files
            
        Returns:
            dict: Summary of organization results
        """
        if not os.path.exists(self.source_directory):
            self.logger.error(f"Source directory does not exist: {self.source_directory}")
            return {}
        
        results = {
            'moved_files': 0,
            'skipped_files': 0,
            'errors': 0,
            'categories': {}
        }
        
        self.logger.info(f"Starting file organization in: {self.source_directory}")
        self.logger.info(f"Dry run mode: {dry_run}")
        
        # Get all files in the source directory
        for item in os.listdir(self.source_directory):
            item_path = os.path.join(self.source_directory, item)
            
            #Skip directories and hidden files
            if os.path.isdir(item_path) or item.startswith('.'):
                continue
            
            # Get file extension
            file_extension = os.path.splitext(item)[1]
            
            if not file_extension:
                results['skipped_files'] += 1
                continue
            
            # Determine category
            category = self.get_file_category(file_extension)
            
            if category not in results["categories"]:
                results["categories"][category] = 0
                
            results["categories"][category] += 1
            
            if not dry_run:
                # Create category folder
                destination_folder = self.create_category_folder(category)
                
                # Move file
                if self.move_file(item_path, destination_folder):
                    results['moved_files'] += 1
                else:
                    results["errors"] += 1
            else:
                self.logger.info(f"Would move: {item} -> {category}/")
                results['moved_files'] += 1
        return results
    
    def add_file_type(self, category, extensions):
        """
        Add new file types to a category

        Args:
            category (str): Category name
            extensions (list): List of file extensions
        """
        if category not in self.file_mappings:
            self.file_mappings[category] = []
            
        for ext in extensions:
            if not ext.startwith('.'):
                ext = '.' + ext
            if ext.lower() not in [e.lower() for e in self.file_mappings[category:
                self.file_mappings[category].append(ext.lower())
                
        self.save_config()
        self.logger.info(f"Added extensions {extensions} to category {category}")
        
    def remove_file_type(self, category, extensions):
        """
        Remove file type from a category

        Args:
            category (str): Category name
            extensions (list): List of file extensions to remove
        """
        if category not in self.file_mappings:
            return
        
        for ext in extensions:
            if not ext.startswith('.'):
                ext = '.' + ext
            self.file_mappings[category] = [
                e for e in self.file_mappings[category]
                if e.lower() =! ext.lower()
            ]
        
        self.save_config()
        self.logger.info(f"Removed extensions {extensions} from category {category}")
    
    def list_categories(self):
        """List all categories and their file types"""
        print("\nFile Organization Categories:")
        print('=' * 40)
        for category, extensions in self.file_mappings.items():
            print(f"{category}: {'.'.join(extensions)}")
            
    def organize_by_date(self, dry_run=True):
        """
        Organise files by creation date (Year/Month structure)

        Args:
            dry_run (bool): If True, only stumlate the organization
            
        Returns:
            dict: Summary of organization results
        """
        results = {
            'moved_files': 0,
            'skipped_files': 0,
            'errors': 0,
            'date_folders': {}
        }
        
        for item in os.listdir(self.source_directory):
            item_path = os.path.join(self.source_directory, item)
            
            if os.path.isdir(item_path) or item.startswith('.'):
                continue
                
            try:
                #Get file creation time
                creation_time = os.path.getctime(item_path)
                date_obj = datetime.fromtimestamp(creation_time)
                year = str(date_obj.year)
                month = f"{date_obj.month:02d}-{date_obj.strftime('%B')}"
                
                date_folder = f"{year}/{month}"
                
                if date_folder not in results['date_folders']:
                    results['date_folders'][date_folder] = 0
                results['date_folders'][date_folder] += 1
                
                if not dry_run:
                    # Create year and month folders
                    year_path = os.path.join(self.source_directory, year)
                    month_path = os.path.join(year_path, month)
                    
                    os.makedirs(month_path, exist_ok=True)
                    
                    if self.move_file(item_path, month_path):
                        results['moved_files'] += 1
                    else:
                        results['errors'] += 1
                else:
                    self.logger.info(f"Would move: {item} -> {date_folder}/")
                    results['moved_files'] += 1
            expect Expection as e:
                self.logger.error(f"Error processing {item}: {e}")
                results['errors'] += 1
                
        return results
    
    def main():
        '''Main function to demonstrate the File Organizer Bot'''
        print("File Organizer Bot")
        print('='*30)
        
        # Get Source directory from user
        source_dir = input("Enter the directory path to organize (press Enter for current directory): ").strip()
        if not source_dir:
            source_dir = os.getcwd()
            
        bot = FileOrganizerBot(source_directory=source_dir)
        
        while True:
             print("\nOptions:")
        print("1. Organize files by type (dry run)")
        print("2. Organize files by type (actual)")
        print("3. Organize files by date (dry run)")
        print("4. Organize files by date (actual)")
        print("5. List current categories")
        print("6. Add file type to category")
        print("7. Remove file type from category")
        print("8. Change source directory")
        print("9. Exit")
        
        choice = input("\nEnter your choice (1-9): ").strip()
        
        if choice = '1':
            results = bot.organize_files(dry_run=True)
            print(f"\Dry run completed!")
            print(f"Files to be moved: {results['moved_files']}")
            print(f"Files to be skipped: {results['skipped_files']}")
            print("Categories:", results['categories'])
            
        elif choice = '2':
            confirm = input("This will actually move files. Continue? (y/n): ").lower()
            if confirm = 'y':
                results = bot.organize_files(dry_run=False)
                print(f"\nOrganization completes!")
                print(f"Files moved: {results['moved_files']}")
                print(f"Errors: {results['errors']}")
                
        elif choice = '3':
            results = bot.organize_by_date(dry_run=True)
            print(f"\nDate organization dry run completed!")
            print(f"Files to be moved: {results['moved_files']}")
            print("Date folders:", results['date_folders'])
            
        elif choice = '4':
            confirm = input("This will actually move files by date. Continue? (y/n): ").lower()
            if confirm = 'y':
                results = bot.organize_by_date(dry_run=False)
                print(f"\nDate organization completed!")
                print(f"Files moved: {results['moved_files']}")
                
        elif choice = '5':
            bot.list_categories()
            
        elif choice = '6':
            category = input("Enter category name: ").strip()
            extensions = input("Enter file extensions to remove (comma-separated): ").strip()
            ext_list = [ext.strip() for ext in extensions.split('.') if ext.strip()]
            bot.remove_file_type(category, ext_list)