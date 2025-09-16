import numpy as np
import librosa
import matplotlib.pyplot as plt
from scipy import signal
from scipy.stats import pearsonr
import soundfile as sf
import warnings
warnings.filterwarnings('ignore')

def load_audio_files(ref_file, test_file):
    """Load both audio files and return their data"""
    print("Loading audio files...")
    
    # Load reference file
    ref_audio, ref_sr = librosa.load(ref_file, sr=None)
    print(f"Reference file: {ref_file}")
    print(f"  - Sample rate: {ref_sr} Hz")
    print(f"  - Duration: {len(ref_audio)/ref_sr:.2f} seconds")
    print(f"  - Samples: {len(ref_audio)}")
    
    # Load test file
    test_audio, test_sr = librosa.load(test_file, sr=None)
    print(f"Test file: {test_file}")
    print(f"  - Sample rate: {test_sr} Hz")
    print(f"  - Duration: {len(test_audio)/test_sr:.2f} seconds")
    print(f"  - Samples: {len(test_audio)}")
    
    return ref_audio, ref_sr, test_audio, test_sr

def basic_comparison(ref_audio, test_audio, ref_sr, test_sr):
    """Perform basic comparison between audio files"""
    print("\n" + "="*50)
    print("BASIC COMPARISON")
    print("="*50)
    
    # Ensure same sample rate
    if ref_sr != test_sr:
        print(f"⚠️  Different sample rates: {ref_sr} vs {test_sr}")
        # Resample test to match reference
        test_audio = librosa.resample(test_audio, orig_sr=test_sr, target_sr=ref_sr)
        test_sr = ref_sr
    
    # Ensure same length
    min_length = min(len(ref_audio), len(test_audio))
    ref_audio = ref_audio[:min_length]
    test_audio = test_audio[:min_length]
    
    print(f"Analyzing {min_length} samples ({min_length/ref_sr:.2f} seconds)")
    
    # Calculate difference
    difference = ref_audio - test_audio
    rms_diff = np.sqrt(np.mean(difference**2))
    max_diff = np.max(np.abs(difference))
    
    print(f"RMS difference: {rms_diff:.6f}")
    print(f"Maximum difference: {max_diff:.6f}")
    print(f"Mean absolute difference: {np.mean(np.abs(difference)):.6f}")
    
    # Correlation
    correlation, p_value = pearsonr(ref_audio, test_audio)
    print(f"Correlation coefficient: {correlation:.6f}")
    print(f"P-value: {p_value:.2e}")
    
    return difference, correlation

def spectral_analysis(ref_audio, test_audio, sr):
    """Analyze spectral differences"""
    print("\n" + "="*50)
    print("SPECTRAL ANALYSIS")
    print("="*50)
    
    # Compute spectrograms
    ref_stft = librosa.stft(ref_audio)
    test_stft = librosa.stft(test_audio)
    
    ref_magnitude = np.abs(ref_stft)
    test_magnitude = np.abs(test_stft)
    
    # Ensure same dimensions for comparison
    min_frames = min(ref_magnitude.shape[1], test_magnitude.shape[1])
    ref_magnitude = ref_magnitude[:, :min_frames]
    test_magnitude = test_magnitude[:, :min_frames]
    
    # Spectral difference
    spectral_diff = ref_magnitude - test_magnitude
    spectral_rms = np.sqrt(np.mean(spectral_diff**2))
    
    print(f"Spectral RMS difference: {spectral_rms:.6f}")
    
    # Frequency analysis
    freqs = librosa.fft_frequencies(sr=sr)
    
    # Find frequency bands with largest differences
    freq_diff = np.mean(np.abs(spectral_diff), axis=1)
    max_diff_freq_idx = np.argmax(freq_diff)
    max_diff_freq = freqs[max_diff_freq_idx]
    
    print(f"Frequency with largest difference: {max_diff_freq:.1f} Hz")
    print(f"Difference at that frequency: {freq_diff[max_diff_freq_idx]:.6f}")
    
    return spectral_diff, freqs

def temporal_analysis(ref_audio, test_audio, sr):
    """Analyze temporal differences"""
    print("\n" + "="*50)
    print("TEMPORAL ANALYSIS")
    print("="*50)
    
    # Energy analysis
    ref_energy = librosa.feature.rms(y=ref_audio)[0]
    test_energy = librosa.feature.rms(y=test_audio)[0]
    
    # Ensure same length
    min_frames = min(len(ref_energy), len(test_energy))
    ref_energy = ref_energy[:min_frames]
    test_energy = test_energy[:min_frames]
    
    energy_diff = ref_energy - test_energy
    print(f"RMS energy difference: {np.mean(np.abs(energy_diff)):.6f}")
    print(f"Max energy difference: {np.max(np.abs(energy_diff)):.6f}")
    
    # Zero crossing rate
    ref_zcr = librosa.feature.zero_crossing_rate(ref_audio)[0]
    test_zcr = librosa.feature.zero_crossing_rate(test_audio)[0]
    
    # Ensure same length
    min_frames = min(len(ref_zcr), len(test_zcr))
    ref_zcr = ref_zcr[:min_frames]
    test_zcr = test_zcr[:min_frames]
    
    zcr_diff = ref_zcr - test_zcr
    print(f"Zero crossing rate difference: {np.mean(np.abs(zcr_diff)):.6f}")
    
    return energy_diff, zcr_diff

def advanced_analysis(ref_audio, test_audio, sr):
    """Perform advanced audio analysis"""
    print("\n" + "="*50)
    print("ADVANCED ANALYSIS")
    print("="*50)
    
    # MFCC analysis
    ref_mfcc = librosa.feature.mfcc(y=ref_audio, sr=sr, n_mfcc=13)
    test_mfcc = librosa.feature.mfcc(y=test_audio, sr=sr, n_mfcc=13)
    
    # Ensure same dimensions
    min_frames = min(ref_mfcc.shape[1], test_mfcc.shape[1])
    ref_mfcc = ref_mfcc[:, :min_frames]
    test_mfcc = test_mfcc[:, :min_frames]
    
    mfcc_diff = ref_mfcc - test_mfcc
    mfcc_rms = np.sqrt(np.mean(mfcc_diff**2))
    print(f"MFCC RMS difference: {mfcc_rms:.6f}")
    
    # Chroma analysis
    ref_chroma = librosa.feature.chroma_stft(y=ref_audio, sr=sr)
    test_chroma = librosa.feature.chroma_stft(y=test_audio, sr=sr)
    
    # Ensure same dimensions
    min_frames = min(ref_chroma.shape[1], test_chroma.shape[1])
    ref_chroma = ref_chroma[:, :min_frames]
    test_chroma = test_chroma[:, :min_frames]
    
    chroma_diff = ref_chroma - test_chroma
    chroma_rms = np.sqrt(np.mean(chroma_diff**2))
    print(f"Chroma RMS difference: {chroma_rms:.6f}")
    
    # Spectral centroid
    ref_centroid = librosa.feature.spectral_centroid(y=ref_audio, sr=sr)[0]
    test_centroid = librosa.feature.spectral_centroid(y=test_audio, sr=sr)[0]
    
    # Ensure same length
    min_frames = min(len(ref_centroid), len(test_centroid))
    ref_centroid = ref_centroid[:min_frames]
    test_centroid = test_centroid[:min_frames]
    
    centroid_diff = ref_centroid - test_centroid
    print(f"Spectral centroid difference: {np.mean(np.abs(centroid_diff)):.1f} Hz")
    
    # Spectral rolloff
    ref_rolloff = librosa.feature.spectral_rolloff(y=ref_audio, sr=sr)[0]
    test_rolloff = librosa.feature.spectral_rolloff(y=test_audio, sr=sr)[0]
    
    # Ensure same length
    min_frames = min(len(ref_rolloff), len(test_rolloff))
    ref_rolloff = ref_rolloff[:min_frames]
    test_rolloff = test_rolloff[:min_frames]
    
    rolloff_diff = ref_rolloff - test_rolloff
    print(f"Spectral rolloff difference: {np.mean(np.abs(rolloff_diff)):.1f} Hz")
    
    return mfcc_diff, chroma_diff, centroid_diff, rolloff_diff

def detect_artifacts(ref_audio, test_audio, sr):
    """Detect potential audio artifacts"""
    print("\n" + "="*50)
    print("ARTIFACT DETECTION")
    print("="*50)
    
    # Check for clipping
    ref_clipped = np.sum(np.abs(ref_audio) >= 0.99)
    test_clipped = np.sum(np.abs(test_audio) >= 0.99)
    
    print(f"Reference clipped samples: {ref_clipped}")
    print(f"Test clipped samples: {test_clipped}")
    
    # Check for silence
    silence_threshold = 0.001
    ref_silent = np.sum(np.abs(ref_audio) < silence_threshold)
    test_silent = np.sum(np.abs(test_audio) < silence_threshold)
    
    print(f"Reference silent samples: {ref_silent}")
    print(f"Test silent samples: {test_silent}")
    
    # Check for sudden changes (potential artifacts)
    ref_diff = np.diff(ref_audio)
    test_diff = np.diff(test_audio)
    
    ref_sudden = np.sum(np.abs(ref_diff) > 0.1)
    test_sudden = np.sum(np.abs(test_diff) > 0.1)
    
    print(f"Reference sudden changes: {ref_sudden}")
    print(f"Test sudden changes: {test_sudden}")

def create_visualizations(ref_audio, test_audio, difference, sr):
    """Create visualizations of the analysis"""
    print("\n" + "="*50)
    print("CREATING VISUALIZATIONS")
    print("="*50)
    
    # Ensure same length for visualization
    min_length = min(len(ref_audio), len(test_audio))
    ref_audio_vis = ref_audio[:min_length]
    test_audio_vis = test_audio[:min_length]
    difference_vis = ref_audio_vis - test_audio_vis
    
    # Time domain comparison
    plt.figure(figsize=(15, 10))
    
    # Plot 1: Waveforms
    plt.subplot(3, 2, 1)
    time = np.linspace(0, min_length/sr, min_length)
    plt.plot(time, ref_audio_vis, alpha=0.7, label='Reference')
    plt.plot(time, test_audio_vis, alpha=0.7, label='Test')
    plt.title('Waveform Comparison')
    plt.xlabel('Time (s)')
    plt.ylabel('Amplitude')
    plt.legend()
    
    # Plot 2: Difference
    plt.subplot(3, 2, 2)
    plt.plot(time, difference_vis)
    plt.title('Difference Signal')
    plt.xlabel('Time (s)')
    plt.ylabel('Amplitude')
    
    # Plot 3: Spectrograms
    plt.subplot(3, 2, 3)
    ref_stft = librosa.stft(ref_audio_vis)
    ref_db = librosa.amplitude_to_db(np.abs(ref_stft))
    librosa.display.specshow(ref_db, sr=sr, x_axis='time', y_axis='hz')
    plt.title('Reference Spectrogram')
    plt.colorbar(format='%+2.0f dB')
    
    plt.subplot(3, 2, 4)
    test_stft = librosa.stft(test_audio_vis)
    test_db = librosa.amplitude_to_db(np.abs(test_stft))
    librosa.display.specshow(test_db, sr=sr, x_axis='time', y_axis='hz')
    plt.title('Test Spectrogram')
    plt.colorbar(format='%+2.0f dB')
    
    # Plot 4: Spectral difference
    plt.subplot(3, 2, 5)
    # Ensure same dimensions for visualization
    min_frames = min(ref_stft.shape[1], test_stft.shape[1])
    ref_stft_vis = ref_stft[:, :min_frames]
    test_stft_vis = test_stft[:, :min_frames]
    spectral_diff = np.abs(ref_stft_vis) - np.abs(test_stft_vis)
    spectral_diff_db = librosa.amplitude_to_db(np.abs(spectral_diff))
    librosa.display.specshow(spectral_diff_db, sr=sr, x_axis='time', y_axis='hz')
    plt.title('Spectral Difference')
    plt.colorbar(format='%+2.0f dB')
    
    # Plot 5: Frequency response
    plt.subplot(3, 2, 6)
    freqs = librosa.fft_frequencies(sr=sr)
    ref_magnitude = np.mean(np.abs(ref_stft), axis=1)
    test_magnitude = np.mean(np.abs(test_stft), axis=1)
    plt.semilogx(freqs[1:], ref_magnitude[1:], label='Reference')
    plt.semilogx(freqs[1:], test_magnitude[1:], label='Test')
    plt.title('Average Frequency Response')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('audio_analysis.png', dpi=300, bbox_inches='tight')
    print("Visualization saved as 'audio_analysis.png'")
    plt.show()

def main():
    """Main analysis function"""
    print("🎵 AUDIO DIFFERENCE ANALYSIS 🎵")
    print("Analyzing the mysterious black box audio transformation...")
    print()
    
    # Load audio files
    ref_audio, ref_sr, test_audio, test_sr = load_audio_files('refFile.wav', 'testFile.wav')
    
    # Perform comprehensive analysis
    difference, correlation = basic_comparison(ref_audio, test_audio, ref_sr, test_sr)
    spectral_diff, freqs = spectral_analysis(ref_audio, test_audio, ref_sr)
    energy_diff, zcr_diff = temporal_analysis(ref_audio, test_audio, ref_sr)
    mfcc_diff, chroma_diff, centroid_diff, rolloff_diff = advanced_analysis(ref_audio, test_audio, ref_sr)
    detect_artifacts(ref_audio, test_audio, ref_sr)
    
    # Create visualizations
    create_visualizations(ref_audio, test_audio, difference, ref_sr)
    
    # Summary
    print("\n" + "="*50)
    print("SUMMARY & CONCLUSIONS")
    print("="*50)
    
    if correlation > 0.99:
        print("✅ Audio files are VERY similar (correlation > 0.99)")
    elif correlation > 0.95:
        print("⚠️  Audio files are similar but have noticeable differences")
    else:
        print("❌ Audio files are significantly different")
    
    rms_diff = np.sqrt(np.mean(difference**2))
    if rms_diff < 0.001:
        print("✅ Very small RMS difference - subtle changes detected")
    elif rms_diff < 0.01:
        print("⚠️  Small RMS difference - minor changes detected")
    else:
        print("❌ Large RMS difference - significant changes detected")
    
    print(f"\nThe black box appears to have made {'subtle' if rms_diff < 0.01 else 'significant'} changes to the audio.")
    print("Check the generated visualization for detailed analysis!")

if __name__ == "__main__":
    main()
