from django.db import models

class VideoUpload(models.Model):
    title = models.CharField(max_length=255, blank=True)
    original_video = models.FileField(upload_to='original/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class ShortClip(models.Model):
    # Changed 'related_output' to 'related_name'
    parent_video = models.ForeignKey(
        VideoUpload, 
        on_delete=models.CASCADE, 
        related_name='clips'
    )
    clip_file = models.FileField(upload_to='clips/')
    transcript = models.TextField(blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)