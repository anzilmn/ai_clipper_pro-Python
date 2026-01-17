import os
import asyncio
import edge_tts
import whisper
from moviepy import VideoFileClip, TextClip, CompositeVideoClip, concatenate_videoclips, AudioFileClip, CompositeAudioClip
import moviepy.video.fx as vfx
import moviepy.audio.fx as afx
from django.conf import settings

# Load Whisper model
model = whisper.load_model("base")

async def generate_voiceover(text, output_path):
    """Generates a high-quality neural AI narration"""
    communicate = edge_tts.Communicate(text, "en-US-GuyNeural")
    await communicate.save(output_path)

def create_summary_video(video_obj):
    input_path = os.path.normpath(video_obj.original_video.path)
    TARGET_DURATION = 90  # Solid 90 seconds
    
    # 1. AI Analysis
    print("🤖 Analyzing full story for 90-second premium summary...")
    result = model.transcribe(input_path, fp16=False)
    segments = result['segments']
    
    # 2. Extract the "Full Story" 
    # Instead of just picking 6 spots, we group the entire transcript into 8 story beats
    num_parts = 8
    chunk_size = max(1, len(segments) // num_parts)
    
    script_parts = []
    video_picks = []

    for i in range(num_parts):
        start_idx = i * chunk_size
        end_idx = (i + 1) * chunk_size
        chunk = segments[start_idx:end_idx]
        
        if chunk:
            # Combine all text in this chunk to form a detailed story sentence
            detailed_text = " ".join([s['text'].strip() for s in chunk])
            
            # Add some narrative flow so it sounds like a documentary
            if i == 0:
                script_parts.append(f"The story begins with a close look at the details, where {detailed_text}.")
            elif i == num_parts - 1:
                script_parts.append(f"Wrapping up the events, we see that {detailed_text}. That concludes our deep dive.")
            else:
                script_parts.append(f"Moving further into the action, the scene captures {detailed_text}.")
            
            # Save the timestamp for the background video
            video_picks.append(chunk[0]['start'])

    full_script = " ".join(script_parts)

    # 4. Generate AI Voiceover
    voice_path = os.path.join(settings.MEDIA_ROOT, 'clips', f"voice_{video_obj.id}.mp3")
    asyncio.run(generate_voiceover(full_script, voice_path))
    narration = AudioFileClip(voice_path)
    
    # 5. Build Clips (Forced to 90s total)
    final_clips = []
    full_video = VideoFileClip(input_path)
    part_duration = TARGET_DURATION / len(script_parts)

    for i, script_text in enumerate(script_parts):
        start_time = video_picks[i]
        
        # Extract clip and force duration
        clip = full_video.subclipped(start_time, start_time + part_duration).without_audio()
        
        # Vertical Crop (9:16)
        w, h = clip.size
        target_w = int(h * (9/16))
        x1 = (w - target_w) // 2
        clip = clip.cropped(x1=x1, y1=0, x2=x1+target_w, y2=h).resized(height=1920)

        # 🎨 PREMIUM SUBTITLE STYLING
        txt_content = script_text.upper()
        font_path = r"C:\Windows\Fonts\arialbd.ttf"
        
        txt = TextClip(
            text=txt_content,
            font=font_path, font_size=65, color='yellow',
            stroke_color='black', stroke_width=3,
            method='caption', size=(int(clip.w * 0.9), None),
            horizontal_align='center'
        ).with_duration(clip.duration).with_position(('center', 1300))
        
        shadow = TextClip(
            text=txt_content,
            font=font_path, font_size=65, color='black',
            method='caption', size=(int(clip.w * 0.9), None),
            horizontal_align='center'
        ).with_duration(clip.duration).with_position(('center', 1305))

        styled_moment = CompositeVideoClip([clip, shadow, txt])
        
        if i == len(script_parts) - 1:
            styled_moment = styled_moment.with_effects([vfx.FadeOut(2.0)])
            
        final_clips.append(styled_moment)

    # 6. Final Video Stitching
    final_video = concatenate_videoclips(final_clips, method="compose")
    
    # 7. Sync Audio
    final_audio = CompositeAudioClip([narration]).with_duration(TARGET_DURATION)
    final_audio = final_audio.with_effects([afx.AudioFadeOut(2.0)])
    final_video = final_video.with_audio(final_audio)
    
    output_filename = f"story_90s_{video_obj.id}.mp4"
    output_dir = os.path.join(settings.MEDIA_ROOT, 'clips')
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    output_path = os.path.join(output_dir, output_filename)
    
    print("🎬 Rendering the 90-second story masterpiece...")
    final_video.write_videofile(
        output_path, codec="libx264", audio_codec="aac", fps=24, threads=4, logger=None
    )
    
    full_video.close()
    narration.close()
    return {'file': f"clips/{output_filename}", 'text': full_script}