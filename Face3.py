import sys
import os
import subprocess
import importlib
import time
import datetime

def install_package(package):
    """Automatically install required packages"""
    try:
        print(f"📦 Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} installed successfully")
        return True
    except Exception as e:
        print(f"❌ Error installing {package}: {e}")
        return False

def check_and_install_packages():
    """Check and install all required packages"""
    print("🔧 Setting up environment automatically...")
    
    packages = ["opencv-python", "numpy", "mss", "pillow"]
    
    for package in packages:
        try:
            if package == "opencv-python":
                import cv2
            elif package == "pillow":
                from PIL import Image
            else:
                importlib.import_module(package)
            print(f"✅ {package} is already installed")
        except ImportError:
            if not install_package(package):
                return False
    
    print("🎉 All packages are ready!")
    return True

# Check and install packages
if not check_and_install_packages():
    print("❌ Some packages could not be installed. Please install manually:")
    print("pip install opencv-python numpy mss pillow")
    sys.exit(1)

# Now import the libraries
import cv2
import numpy as np
from mss import mss
from PIL import Image, ImageDraw

class ScreenCapture:
    """Alternative screen capture methods if MSS fails"""
    @staticmethod
    def capture_with_pil():
        """Capture screen using PIL/PyAutoGUI"""
        try:
            import pyautogui
            screenshot = pyautogui.screenshot()
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except:
            return None
    
    @staticmethod
    def capture_with_mss():
        """Capture screen using MSS"""
        try:
            sct = mss()
            monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)
            return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        except:
            return None

class VideoRecorder:
    def __init__(self):
        self.video_writer = None
        self.recording = False
        self.output_path = ""
        self.frame_size = None
        self.last_frame_time = 0
        self.frame_interval = 0.1  # حداقل فاصله بین فریم‌ها (10 FPS)
    
    def start_recording(self, frame_size, output_dir=None):
        """Start recording video"""
        try:
            if output_dir is None:
                if os.path.exists("C:"):
                    output_dir = "C:/FaceDetectionVideos"
                else:
                    output_dir = "./FaceDetectionVideos"
            
            os.makedirs(output_dir, exist_ok=True)
            
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            self.output_path = os.path.join(output_dir, f"face_detection_{timestamp}.mp4")
            
            # استفاده از FPS پایین‌تر
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = 10.0  # کاهش از 20 به 10 FPS
            
            self.video_writer = cv2.VideoWriter(self.output_path, fourcc, fps, frame_size)
            self.recording = True
            self.frame_size = frame_size
            self.last_frame_time = time.time()
            
            print(f"🎥 Recording started: {self.output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error starting recording: {e}")
            return False
    
    def write_frame(self, frame):
        """Write frame with timing control"""
        if self.recording and self.video_writer is not None:
            try:
                current_time = time.time()
                # فقط اگر زمان کافی گذشته باشد، فریم را ذخیره کن
                if current_time - self.last_frame_time >= self.frame_interval:
                    if frame.shape[1] != self.frame_size[0] or frame.shape[0] != self.frame_size[1]:
                        frame = cv2.resize(frame, self.frame_size)
                    
                    self.video_writer.write(frame)
                    self.last_frame_time = current_time
                    return True
                return False
            except Exception as e:
                print(f"⚠️ Error writing frame: {e}")
                return False
        return False
    
    def stop_recording(self):
        """Stop recording and release resources"""
        if self.recording and self.video_writer is not None:
            try:
                self.video_writer.release()
                self.recording = False
                print(f"💾 Recording saved: {self.output_path}")
                
                if os.path.exists(self.output_path):
                    file_size = os.path.getsize(self.output_path) / (1024 * 1024)
                    print(f"📁 File size: {file_size:.2f} MB")
                    print(f"📁 Full path: {os.path.abspath(self.output_path)}")
                
                return self.output_path
            except Exception as e:
                print(f"❌ Error stopping recording: {e}")
                return None
        return None

class FaceDetector:
    def __init__(self):
        self.setup_detector()
        self.setup_capture()
        self.video_recorder = VideoRecorder()
        self.is_recording = False
        
    def setup_detector(self):
        """Setup face detector"""
        try:
            # Use OpenCV's Haar Cascade
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                print("❌ Face detection file not found!")
                # Download face detection file if missing
                self.download_haar_cascade()
            else:
                print("✅ Face detector is ready")
                
        except Exception as e:
            print(f"❌ Error setting up detector: {e}")
            sys.exit(1)
    
    def download_haar_cascade(self):
        """Download Haar cascade file if missing"""
        print("📥 Downloading face detection file...")
        try:
            import urllib.request
            url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
            urllib.request.urlretrieve(url, "haarcascade_frontalface_default.xml")
            self.face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
            print("✅ Face detection file downloaded")
        except Exception as e:
            print(f"❌ Error downloading face detection file: {e}")
    
    def setup_capture(self):
        """Setup screen capture method"""
        self.use_mss = True
        self.sct = None
        
        try:
            self.sct = mss()
            print("✅ Using MSS for screen capture")
        except Exception as e:
            print(f"⚠️ MSS not available: {e}")
            self.use_mss = False
            # Install pyautogui as alternative
            try:
                import pyautogui
                print("✅ Using PyAutoGUI for screen capture")
            except ImportError:
                print("📦 Installing PyAutoGUI...")
                if install_package("pyautogui"):
                    import pyautogui
                    print("✅ PyAutoGUI installed")
                else:
                    print("❌ No screen capture method available")
                    sys.exit(1)
    
    def capture_screen(self):
        """Capture screen using the best available method"""
        if self.use_mss and self.sct:
            try:
                monitor = self.sct.monitors[1] if len(self.sct.monitors) > 1 else self.sct.monitors[0]
                screenshot = self.sct.grab(monitor)
                img = np.array(screenshot)
                return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            except Exception as e:
                print(f"⚠️ MSS error: {e}")
                self.use_mss = False
                return self.capture_screen()
        else:
            try:
                import pyautogui
                screenshot = pyautogui.screenshot()
                return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            except Exception as e:
                print(f"❌ Screen capture error: {e}")
                return None
    
    def detect_faces(self, img):
        """Detect faces in image"""
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            return faces
        except Exception as e:
            print(f"⚠️ Face detection error: {e}")
            return []
    
    def draw_detections(self, img, faces):
        """Draw circles around detected faces"""
        for (x, y, w, h) in faces:
            # Calculate center and radius
            center_x = x + w // 2
            center_y = y + h // 2
            radius = max(w, h) // 2
            
            # Green circle
            cv2.circle(img, (center_x, center_y), radius, (0, 255, 0), 3)
            
            # Blue rectangle
            cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
            
            # Text label
            cv2.putText(img, "Face", (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return img
    
    def toggle_recording(self, frame_size):
        """Toggle recording on/off"""
        if not self.is_recording:
            # Start recording
            if self.video_recorder.start_recording(frame_size):
                self.is_recording = True
                return True
            else:
                return False
        else:
            # Stop recording
            output_path = self.video_recorder.stop_recording()
            self.is_recording = False
            return output_path is not None
    
    def run(self):
        """Main program execution"""
        print("\n" + "="*60)
        print("🎯 Face Detection Program Started!")
        print("="*60)
        print("📋 Instructions:")
        print("  • Green circles will be drawn around detected faces")
        print("  • To quit: Press 'q' or 'ESC'")
        print("  • To pause/resume: Press 'p'")
        print("  • To start/stop recording: Press 'r'")
        print("="*60)
        
        paused = False
        frame_count = 0
        start_time = time.time()
        fps = 0  # Initialize fps variable
        original_frame_size = None
        
        try:
            while True:
                if not paused:
                    # Capture screen
                    img = self.capture_screen()
                    if img is None:
                        continue
                    
                    # Store original frame size for recording
                    if original_frame_size is None:
                        original_frame_size = (img.shape[1], img.shape[0])
                    
                    # Detect faces
                    faces = self.detect_faces(img)
                    
                    # Draw detection results
                    img = self.draw_detections(img, faces)
                    
                    # Calculate FPS
                    frame_count += 1
                    current_time = time.time()
                    elapsed_time = current_time - start_time
                    
                    if elapsed_time > 1:  # Update FPS every second
                        fps = frame_count / elapsed_time
                        frame_count = 0
                        start_time = current_time
                    
                    # Write frame to video if recording
                    if self.is_recording:
                        self.video_recorder.write_frame(img)
                    
                    # Display information
                    cv2.putText(img, f"Faces: {len(faces)}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    cv2.putText(img, f"FPS: {fps:.1f}", (10, 70), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    
                    # Recording status
                    recording_status = "RECORDING ●" if self.is_recording else "Recording: Press 'r'"
                    recording_color = (0, 0, 255) if self.is_recording else (255, 255, 255)
                    cv2.putText(img, recording_status, (10, 100), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, recording_color, 1)
                    
                    cv2.putText(img, "Press 'q' to quit | 'p' to pause | 'r' to record", (10, 130), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                else:
                    # Display paused message
                    cv2.putText(img, "PAUSED - Press 'p' to resume", 
                               (img.shape[1]//2-150, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                
                # Display window
                cv2.imshow("Face Detection - Real Time", img)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # q or ESC
                    break
                elif key == ord('p'):  # p for pause/resume
                    paused = not paused
                    print("⏸️ Paused" if paused else "▶️ Resumed")
                elif key == ord('r'):  # r for recording
                    if original_frame_size:
                        if not self.is_recording:
                            if self.toggle_recording(original_frame_size):
                                print("🔴 Recording started...")
                            else:
                                print("❌ Failed to start recording")
                        else:
                            if self.toggle_recording(original_frame_size):
                                print("⏹️ Recording stopped and saved")
                            else:
                                print("❌ Failed to stop recording")
                    else:
                        print("⚠️ Cannot start recording - no frame size available")
                
        except KeyboardInterrupt:
            print("\n⏹️ Program stopped by user")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        finally:
            # Stop recording if still active
            if self.is_recording:
                print("🔄 Stopping active recording...")
                self.video_recorder.stop_recording()
            
            cv2.destroyAllWindows()
            print("✅ Program closed successfully")

def main():
    """Main function"""
    print("🚀 Starting Face Detection Program...")
    
    try:
        # Create directory for videos if it doesn't exist
        video_dir = "C:/FaceDetectionVideos" if os.path.exists("C:") else "./FaceDetectionVideos"
        os.makedirs(video_dir, exist_ok=True)
        print(f"📁 Videos will be saved to: {os.path.abspath(video_dir)}")
        
        detector = FaceDetector()
        detector.run()
        
    except Exception as e:
        print(f"❌ Error running program: {e}")
        print("\n🔧 Please ensure:")
        print("1. You have internet connection (for package installation)")
        print("2. Python 3.6+ is installed")
        print("3. You have administrator privileges if required")

if __name__ == "__main__":
    main()