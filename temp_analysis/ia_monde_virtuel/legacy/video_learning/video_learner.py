
import os
import subprocess
from pathlib import Path
import numpy as np
import faiss
import json
import tempfile
from deepface import DeepFace
import mediapipe as mp
import cv2
from typing import List, Dict

# WARNING: Use only on publicly available or consented videos. Do not violate privacy.

class VideoLearner:
    def __init__(self, index_path='video_human_behaviors.faiss', metadata_path='video_metadata.json'):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dim = 512  # embedding size (example)
        self.index = None
        self.metadata = []
        self._load_or_create_index()

    def _load_or_create_index(self):
        if Path(self.index_path).exists():
            self.index = faiss.read_index(self.index_path)
        else:
            self.index = faiss.IndexFlatL2(self.dim)
        if Path(self.metadata_path).exists():
            with open(self.metadata_path, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = []

    def _save_index(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def download_video(self, url: str, output_dir="videos"):
        os.makedirs(output_dir, exist_ok=True)
        out_template = os.path.join(output_dir, "%(title)s.%(ext)s")
        # uses yt-dlp, ensure installed
        cmd = ["yt-dlp", "-f", "best", "-o", out_template, url]
        subprocess.run(cmd, check=True)
        # find downloaded file
        files = list(Path(output_dir).glob("*"))
        return files[-1] if files else None

    def extract_features_from_frame(self, frame):
        # Pose estimation via MediaPipe
        mp_pose = mp.solutions.pose
        with mp_pose.Pose(static_image_mode=False) as pose:
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image_rgb)
            pose_vec = []
            if results.pose_landmarks:
                for lm in results.pose_landmarks.landmark:
                    pose_vec.extend([lm.x, lm.y, lm.z, lm.visibility])
            pose_vec = np.array(pose_vec) if pose_vec else np.zeros(33*4)
        # Emotion/face analysis via DeepFace
        try:
            face_analysis = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
            emotion_vec = []
            if isinstance(face_analysis, list):
                face_analysis = face_analysis[0]
            emotions = face_analysis.get("emotion", {})
            for k in sorted(emotions.keys()):
                emotion_vec.append(emotions[k])
            emotion_vec = np.array(emotion_vec)
        except Exception:
            emotion_vec = np.zeros(8)
        # Combine vectors (simple concatenation then reduce to dim)
        combined = np.concatenate([pose_vec.flatten(), emotion_vec.flatten()])
        # Reduce to fixed dimension via simple padding/truncation or PCA (stub)
        # Here we just take first self.dim values, pad if needed
        vec = np.zeros(self.dim, dtype=np.float32)
        flat = combined.flatten()
        take = min(len(flat), self.dim)
        vec[:take] = flat[:take]
        return vec

    def process_video(self, video_path: str, label: str = None):
        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        aggregated = np.zeros(self.dim, dtype=np.float32)
        count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            # Sample every N frames to reduce cost
            if count % 30 == 0:
                feature = self.extract_features_from_frame(frame)
                aggregated += feature
            count += 1
        cap.release()
        if count == 0:
            return
        averaged = aggregated / max(1, (count // 30))
        # Normalize
        averaged = averaged.astype('float32')
        self.index.add(np.expand_dims(averaged, axis=0))
        entry = {
            "label": label or os.path.basename(video_path),
            "video_path": video_path,
            "timestamp": time.time(),
            "frame_samples": count // 30
        }
        self.metadata.append(entry)
        self._save_index()

    def query_similar(self, query_vec, top_k=5):
        if self.index.ntotal == 0:
            return []
        D, I = self.index.search(np.expand_dims(query_vec, axis=0), top_k)
        results = []
        for idx in I[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])
        return results

    def summarize_human_behavior(self):
        # basic summary of all stored behavior embeddings
        summary = {"total_videos": len(self.metadata)}
        return summary

if __name__ == "__main__":
    learner = VideoLearner()
    # Example usage: download and process a public domain video
    url = "https://www.youtube.com/watch?v=5qap5aO4i9A"  # lo-fi stream as placeholder
    video_file = learner.download_video(url)
    if video_file:
        learner.process_video(str(video_file), label="example_lofi")
        print("Summary:", learner.summarize_human_behavior())
