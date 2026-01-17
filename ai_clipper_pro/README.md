python -m venv venv
.\venv\Scripts\activate

pip install -r requirements.txt

Install FFmpeg (The "Must-Do" Step)
Since you're on Windows, you need the actual .exe files for FFmpeg.

Go to gyan.dev.

ffmpeg-git-full.7z
.ver .sha256

Rename the extracted folder to just ffmpeg.

Move that folder to your C: Drive.

C:\ffmpeg\bin  ---> edit envirnmntal varibale (system variable --path)

Unzip it and move the folder to your C:\ drive (e.g., C:\ffmpeg).

Inside that folder, there is a bin folder. You must add C:\ffmpeg\bin to your Windows Environment Variables (Path).

Restart your PowerShell/VS Code after doing this so it detects the change.