# app/utils/dream_analyzer.py
import numpy as np

def analyze_dream(eeg_data):
    """Main dream analysis function"""
    try:
        if eeg_data['status'] != 'success':
            return {'status': 'error', 'message': eeg_data.get('message', 'EEG processing failed')}
        
        # Get average band powers across all channels
        avg_bands = {band: np.mean(powers) for band, powers in eeg_data['band_powers'].items()}
        
        # Normalize band powers for better interpretation
        total_power = sum(avg_bands.values())
        if total_power > 0:
            normalized_bands = {k: (v / total_power) * 100 for k, v in avg_bands.items()}
        else:
            normalized_bands = {k: 0 for k in avg_bands.keys()}
        
        # Determine sleep stage and dream characteristics
        sleep_stage = determine_sleep_stage(normalized_bands)
        dream_intensity = calculate_dream_intensity(normalized_bands)
        dream_narrative = generate_dream_narrative(normalized_bands, sleep_stage, dream_intensity)
        emotional_state = analyze_emotional_state(normalized_bands)
        cognitive_activity = analyze_cognitive_activity(normalized_bands)
        characteristics = identify_dream_characteristics(normalized_bands)
        
        # Generate detailed dream interpretation
        dream_interpretation = {
            'narrative': dream_narrative,
            'sleep_stage': sleep_stage,
            'dream_intensity': dream_intensity,
            'emotional_state': emotional_state,
            'cognitive_activity': cognitive_activity,
            'characteristics': characteristics
        }
        
        return {
            'status': 'success',
            'dream_state': sleep_stage['name'],
            'dream_interpretation': dream_interpretation,
            'analysis': {
                'dream_state': sleep_stage['name'],
                'dominant_band': max(avg_bands, key=avg_bands.get),
                'band_powers': {k: round(v, 4) for k, v in avg_bands.items()},
                'band_percentages': {k: round(v, 2) for k, v in normalized_bands.items()},
                'duration_seconds': eeg_data['file_info']['duration'],
                'sampling_frequency': eeg_data['file_info']['sfreq'],
                'channel_count': len(eeg_data['file_info']['channels'])
            }
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            'status': 'error',
            'message': f"Analysis error: {str(e)}"
        }


def determine_sleep_stage(normalized_bands):
    """Determine sleep stage based on brain wave patterns"""
    delta = normalized_bands.get('delta', 0)
    theta = normalized_bands.get('theta', 0)
    alpha = normalized_bands.get('alpha', 0)
    beta = normalized_bands.get('beta', 0)
    
    if delta > 50:
        return {
            'name': 'Deep Sleep (N3)',
            'description': 'Deep, restorative sleep with slow brain waves',
            'dream_likelihood': 'Low - Dreams rare or not remembered'
        }
    elif theta > 30 and delta > 20:
        return {
            'name': 'REM Sleep',
            'description': 'Rapid Eye Movement sleep - primary dreaming stage',
            'dream_likelihood': 'Very High - Vivid, narrative dreams likely'
        }
    elif theta > 30:
        return {
            'name': 'Light Sleep (N1/N2)',
            'description': 'Transitional sleep stage',
            'dream_likelihood': 'Moderate - Brief, fragmented dreams possible'
        }
    elif alpha > 30:
        return {
            'name': 'Drowsy/Relaxed Wakefulness',
            'description': 'Relaxed state with eyes closed',
            'dream_likelihood': 'Low - Hypnagogic imagery possible'
        }
    else:
        return {
            'name': 'Alert Wakefulness',
            'description': 'Active, alert state',
            'dream_likelihood': 'None - Conscious thought, not dreaming'
        }


def calculate_dream_intensity(normalized_bands):
    """Calculate dream intensity from 1-10"""
    theta = normalized_bands.get('theta', 0)
    alpha = normalized_bands.get('alpha', 0)
    beta = normalized_bands.get('beta', 0)
    
    # REM sleep has high theta with moderate beta
    rem_score = (theta / 100) * 6 + (beta / 100) * 3
    intensity = min(10, rem_score * 10)
    
    if intensity >= 7:
        return {'score': round(intensity, 1), 'level': 'Very High', 'description': 'Intense, vivid dreams'}
    elif intensity >= 5:
        return {'score': round(intensity, 1), 'level': 'High', 'description': 'Clear, memorable dreams'}
    elif intensity >= 3:
        return {'score': round(intensity, 1), 'level': 'Moderate', 'description': 'Some dream activity'}
    else:
        return {'score': round(intensity, 1), 'level': 'Low', 'description': 'Minimal dream activity'}


def analyze_emotional_state(normalized_bands):
    """Analyze emotional content of dreams"""
    alpha = normalized_bands.get('alpha', 0)
    theta = normalized_bands.get('theta', 0)
    beta = normalized_bands.get('beta', 0)
    
    emotions = []
    
    if alpha > 35:
        emotions.append('Calm and peaceful imagery')
    if theta > 40 and beta < 20:
        emotions.append('Deep emotional processing')
    if beta > 30:
        emotions.append('Anxiety or active problem-solving')
    if theta > 30 and alpha > 20:
        emotions.append('Creative, imaginative content')
    
    if not emotions:
        emotions.append('Neutral emotional state')
    
    return {
        'primary_emotions': emotions,
        'description': ' | '.join(emotions)
    }


def analyze_cognitive_activity(normalized_bands):
    """Analyze cognitive processes during dreams"""
    beta = normalized_bands.get('beta', 0)
    theta = normalized_bands.get('theta', 0)
    
    if beta > 30:
        return {
            'level': 'High',
            'description': 'Active mental processing, possibly lucid dreaming or problem-solving'
        }
    elif theta > 30 and beta > 15:
        return {
            'level': 'Moderate',
            'description': 'Memory consolidation and narrative dream construction'
        }
    elif theta > 30:
        return {
            'level': 'Low-Moderate',
            'description': 'Passive dream experience with emotional processing'
        }
    else:
        return {
            'level': 'Minimal',
            'description': 'Reduced cognitive activity, deep rest'
        }


def identify_dream_characteristics(normalized_bands):
    """Identify specific dream characteristics"""
    characteristics = []
    
    theta = normalized_bands.get('theta', 0)
    alpha = normalized_bands.get('alpha', 0)
    beta = normalized_bands.get('beta', 0)
    gamma = normalized_bands.get('gamma', 0)
    delta = normalized_bands.get('delta', 0)
    
    # REM sleep indicators
    if theta > 30 and beta > 10 and delta < 30:
        characteristics.append({
            'type': 'REM Dream Activity',
            'confidence': 'High',
            'description': 'Strong indicators of narrative, story-like dreams'
        })
    
    # Lucid dreaming markers
    if beta > 25 and gamma > 3:
        characteristics.append({
            'type': 'Possible Lucid Dreaming',
            'confidence': 'Moderate',
            'description': 'Elevated awareness during dreaming state'
        })
    
    # Memory consolidation
    if theta > 25 and alpha > 15:
        characteristics.append({
            'type': 'Memory Processing',
            'confidence': 'High',
            'description': 'Active memory consolidation and integration'
        })
    
    # Emotional dreams
    if theta > 35 and alpha > 20:
        characteristics.append({
            'type': 'Emotional Dream Content',
            'confidence': 'Moderate',
            'description': 'Dreams likely processing emotional experiences'
        })
    
    if not characteristics:
        characteristics.append({
            'type': 'Restorative Sleep',
            'confidence': 'High',
            'description': 'Deep, dreamless or minimally recalled sleep'
        })
    
    return characteristics


def generate_dream_narrative(normalized_bands, sleep_stage, dream_intensity):
    """Generate a detailed narrative description of potential dream content"""
    theta = normalized_bands.get('theta', 0)
    alpha = normalized_bands.get('alpha', 0)
    beta = normalized_bands.get('beta', 0)
    gamma = normalized_bands.get('gamma', 0)
    delta = normalized_bands.get('delta', 0)
    
    narratives = []
    dream_story = []
    
    # Generate creative dream content based on patterns
    if sleep_stage['name'] == 'REM Sleep':
        # REM sleep - generate vivid dream narrative
        dream_story.append("**Your Dream Journey:**\n")
        
        if beta > 25:
            dream_story.append("You found yourself in a complex scenario, perhaps solving puzzles or navigating intricate social situations. Your mind was actively working through problems, creating elaborate storylines with cause and effect.")
        elif beta > 15:
            dream_story.append("You experienced a narrative dream with a clear storyline - there were characters, dialogue, and events unfolding in sequence, much like watching or participating in a movie.")
        else:
            dream_story.append("Your dreams flowed like abstract poetry, with scenes shifting smoothly from one to another without rigid logic or structure.")
        
        if alpha > 30:
            dream_story.append("\n\nThe atmosphere was predominantly peaceful and serene. You might have found yourself in natural settings - walking through forests, floating in calm water, or wandering through beautiful gardens. Colors were soft and warm, and there was a sense of safety and tranquility.")
        elif alpha > 20:
            dream_story.append("\n\nThere were moments of calm interspersed with gentle activity. Perhaps you were having pleasant conversations with familiar faces, or exploring interesting but non-threatening environments.")
        else:
            dream_story.append("\n\nThe dream environment was dynamic and energetic. You were likely moving through various locations, engaging with multiple characters, or involved in active scenarios that kept your attention shifting.")
        
        if theta > 40:
            dream_story.append("\n\nStrong emotional undertones colored your entire dream experience. You were processing deep feelings - perhaps revisiting memories, working through relationships, or experiencing profound connections with others. The emotional content was more significant than the specific events.")
        
        if gamma > 3:
            dream_story.append("\n\nThere were moments of sudden clarity or insight during your dreams. You might have briefly realized you were dreaming (lucid moments), or had 'aha' experiences where complex ideas suddenly made sense.")
        
        if beta > 20 and theta > 35:
            dream_story.append("\n\nYour dream incorporated recent memories and experiences, weaving them into the narrative. Your brain was actively consolidating the day's events, integrating new information with existing knowledge.")
        
        narratives.append(''.join(dream_story))
        narratives.append("\n\n**Sleep Stage Analysis:**")
        narratives.append("This EEG pattern indicates you were in REM (Rapid Eye Movement) sleep, the stage most associated with vivid, memorable dreams. Your brain activity resembled wakefulness in many ways, but your body was in deep muscular relaxation.")
    
    elif sleep_stage['name'] == 'Deep Sleep (N3)':
        dream_story.append("**Your Sleep Experience:**\n")
        dream_story.append("You were in profound, restorative deep sleep. During this stage, your brain was focused on physical recovery and memory consolidation rather than generating vivid dreams.")
        dream_story.append("\n\nIf any dream imagery occurred, it would have been minimal and abstract - perhaps brief flashes of simple shapes, colors, or very basic sensations. Most likely, you would not recall any dreams from this period.")
        dream_story.append("\n\nYour brain waves showed the slow, synchronized patterns characteristic of the deepest sleep stage. This is when your body does its most important repair work - tissue growth, immune system strengthening, and energy restoration.")
        
        narratives.append(''.join(dream_story))
    
    elif sleep_stage['name'] == 'Light Sleep (N1/N2)':
        dream_story.append("**Your Sleep Experience:**\n")
        dream_story.append("You were in light, transitional sleep. This stage produces brief, fragmented mental imagery rather than full narrative dreams.")
        
        if theta > 30:
            dream_story.append("\n\nYou likely experienced fleeting images that appeared and disappeared without forming a coherent story. These might have included:")
            dream_story.append("\n- Faces of people you know (or strangers)")
            dream_story.append("\n- Brief scenes from familiar places")
            dream_story.append("\n- Disconnected objects or symbols")
            dream_story.append("\n- Sudden sensations like falling or floating")
            dream_story.append("\n\nThese images probably felt dreamlike but weren't organized into a narrative with beginning, middle, and end.")
        else:
            dream_story.append("\n\nYour mental activity was minimal during this period. You were hovering in the quiet space between wakefulness and deeper sleep, with little dream generation.")
        
        narratives.append(''.join(dream_story))
    
    elif 'Drowsy' in sleep_stage['name']:
        dream_story.append("**Your Hypnagogic Experience:**\n")
        dream_story.append("You were in the threshold state between wakefulness and sleep - a unique consciousness phase called the hypnagogic state.")
        dream_story.append("\n\nDuring this fascinating liminal period, you may have experienced:")
        dream_story.append("\n- Visual phenomena: Geometric patterns, swirling colors, or kaleidoscopic imagery")
        dream_story.append("\n- Brief hallucinations: Flashes of faces, landscapes, or abstract forms")
        dream_story.append("\n- Physical sensations: Feelings of floating, falling, or expanding")
        dream_story.append("\n- Auditory experiences: Hearing your name called, music, or unintelligible voices")
        dream_story.append("\n- Sudden insights: Creative ideas or solutions that seem to appear from nowhere")
        
        if alpha > 30:
            dream_story.append("\n\nThe experience was likely peaceful and meditative, with gentle imagery flowing through your consciousness like clouds drifting across the sky.")
        
        dream_story.append("\n\nThis is a highly creative state that many artists and inventors have deliberately cultivated to access novel ideas.")
        
        narratives.append(''.join(dream_story))
    
    else:
        dream_story.append("**Your Consciousness State:**\n")
        dream_story.append("The brain wave patterns indicate you were awake or in a very light relaxed state during this recording.")
        
        if alpha > 40:
            dream_story.append("\n\nYou were in a relaxed, meditative state with eyes likely closed. While not dreaming in the traditional sense, you might have experienced:")
            dream_story.append("\n- Mental imagery or daydreams")
            dream_story.append("\n- Wandering thoughts and memories")
            dream_story.append("\n- Internal dialogue or planning")
            dream_story.append("\n\nThis is more like conscious imagination than sleep-based dreaming.")
        else:
            dream_story.append("\n\nYour brain activity showed patterns of alert wakefulness. Any mental imagery would have been conscious thoughts, memories, or daydreams rather than true dreams.")
        
        narratives.append(''.join(dream_story))
    
    # Add intensity-based details
    if dream_intensity['level'] in ['High', 'Very High'] and 'REM' in sleep_stage['name']:
        narratives.append(f"\n\n**Dream Vividness:** {dream_intensity['level']}")
        narratives.append("\nIf you were awakened immediately after this period, you would likely remember your dreams in remarkable detail - the colors, emotions, conversations, and even subtle nuances of the experience. These are the dreams that stay with you throughout the day.")
    
    return '\n'.join(narratives)