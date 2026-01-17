from django.shortcuts import render, redirect
from .models import VideoUpload, ShortClip
from .utils import create_summary_video
import os, zipfile
from django.http import HttpResponse
from django.conf import settings

def home(request):
    if request.method == 'POST' and request.FILES.get('video_file'):
        uploaded_file = request.FILES['video_file']
        video_obj = VideoUpload.objects.create(title=uploaded_file.name, original_video=uploaded_file)
        try:
            summary_data = create_summary_video(video_obj)
            ShortClip.objects.create(
                parent_video=video_obj, 
                clip_file=summary_data['file'], 
                transcript=summary_data['text']
            )
        except Exception as e:
            print(f"❌ Engine Error: {e}")
        return redirect('home')

    clips = ShortClip.objects.all().order_by('-created_at')
    return render(request, 'clipper/home.html', {'clips': clips})

def download_zip(request):
    clips = ShortClip.objects.all()
    if not clips: return redirect('home')
    response = HttpResponse(content_type='application/zip')
    response['Content-Disposition'] = 'attachment; filename="AI_Summaries.zip"'
    with zipfile.ZipFile(response, 'w') as zf:
        for clip in clips:
            if os.path.exists(clip.clip_file.path):
                zf.write(clip.clip_file.path, os.path.basename(clip.clip_file.path))
    return response

def delete_all(request):
    if request.method == 'POST':
        ShortClip.objects.all().delete()
        VideoUpload.objects.all().delete()
        media_path = settings.MEDIA_ROOT
        for folder in ['original', 'clips']:
            folder_path = os.path.join(media_path, folder)
            if os.path.exists(folder_path):
                for f in os.listdir(folder_path):
                    try: os.unlink(os.path.join(folder_path, f))
                    except: pass
        return redirect('home')