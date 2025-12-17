# app/utils/eeg_processor.py
import numpy as np
import mne
import os

def process_eeg(filepath):
    try:
        # Determine file type and load accordingly
        file_ext = os.path.splitext(filepath)[1].lower()
        
        # Load the EEG file based on extension
        if file_ext == '.edf':
            raw = mne.io.read_raw_edf(filepath, preload=True, verbose=False)
        elif file_ext == '.bdf':
            raw = mne.io.read_raw_bdf(filepath, preload=True, verbose=False)
        elif file_ext == '.fif':
            raw = mne.io.read_raw_fif(filepath, preload=True, verbose=False)
        elif file_ext == '.vhdr':
            raw = mne.io.read_raw_brainvision(filepath, preload=True, verbose=False)
        else:
            return {
                'status': 'error',
                'message': f'Unsupported file format: {file_ext}'
            }
        
        # Set channel types if not already set
        if raw.info['nchan'] > 0:
            # Try to set all channels as EEG if not already typed
            current_types = raw.get_channel_types()
            if 'misc' in current_types or 'stim' in current_types:
                # Get channel names that need to be set as EEG
                misc_chs = [ch for ch, ch_type in zip(raw.ch_names, current_types) 
                           if ch_type in ['misc', 'stim']]
                if misc_chs:
                    raw.set_channel_types({ch: 'eeg' for ch in misc_chs})
        
        # Basic info about the recording
        info = {
            'duration': raw.times[-1],
            'sfreq': raw.info['sfreq'],
            'channels': raw.ch_names,
        }
        
        # Pick only EEG channels for analysis
        raw_eeg = raw.copy().pick_types(eeg=True, exclude=[])
        
        if len(raw_eeg.ch_names) == 0:
            return {
                'status': 'error',
                'message': 'No EEG channels found in the file. The file may not contain standard EEG data.'
            }
        
        # Basic frequency analysis
        raw_eeg.filter(1, 40, verbose=False)  # Bandpass filter
        
        # Compute PSD - MNE 1.5.1 uses compute_psd method
        spectrum = raw_eeg.compute_psd(method='welch', fmin=1, fmax=40, verbose=False)
        psd = spectrum.get_data()
        freqs = spectrum.freqs
        
        # Calculate band powers
        def band_power(psd, freqs, band):
            idx = np.logical_and(freqs >= band[0], freqs <= band[1])
            return np.mean(psd[:, idx], axis=1).tolist()
        
        bands = {
            'delta': (1, 4),
            'theta': (4, 8),
            'alpha': (8, 13),
            'beta': (13, 30),
            'gamma': (30, 40)
        }
        
        band_powers = {band: band_power(psd, freqs, band_range) 
                      for band, band_range in bands.items()}
        
        return {
            'status': 'success',
            'file_info': info,
            'band_powers': band_powers,
            'channels': raw_eeg.ch_names
        }
        
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }