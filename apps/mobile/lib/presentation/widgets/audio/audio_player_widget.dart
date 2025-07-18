import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/audio_player_provider.dart';
import '../../providers/theme_provider.dart';

/// Reusable audio player widget for AI responses
class AudioPlayerWidget extends StatefulWidget {
  final String? audioSource;
  final VoidCallback? onPlaybackComplete;
  final bool showControls;
  final bool showProgress;
  final double? initialVolume;

  const AudioPlayerWidget({
    Key? key,
    this.audioSource,
    this.onPlaybackComplete,
    this.showControls = true,
    this.showProgress = false,
    this.initialVolume,
  }) : super(key: key);

  @override
  State<AudioPlayerWidget> createState() => _AudioPlayerWidgetState();
}

class _AudioPlayerWidgetState extends State<AudioPlayerWidget> {
  @override
  void initState() {
    super.initState();
    _initializePlayer();
  }

  Future<void> _initializePlayer() async {
    final audioProvider = Provider.of<AudioPlayerProvider>(context, listen: false);
    
    try {
      await audioProvider.initialize();
      
      if (widget.initialVolume != null) {
        await audioProvider.setVolume(widget.initialVolume!);
      }
    } catch (e) {
      debugPrint('Failed to initialize audio player: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Consumer2<AudioPlayerProvider, ThemeProvider>(
      builder: (context, audioProvider, themeProvider, child) {
        return Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: themeProvider.currentTheme.cardColor,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: themeProvider.currentTheme.dividerColor,
              width: 1,
            ),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Audio source info
              if (audioProvider.currentAudioSource != null)
                Row(
                  children: [
                    Icon(
                      Icons.audiotrack,
                      color: themeProvider.currentTheme.primaryColor,
                      size: 16,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        audioProvider.currentAudioSource!,
                        style: TextStyle(
                          fontSize: 12,
                          color: themeProvider.currentTheme.textTheme.bodySmall?.color,
                        ),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              
              // Error message
              if (audioProvider.errorMessage != null)
                Container(
                  margin: const EdgeInsets.only(top: 8),
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: Colors.red.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: Colors.red.withOpacity(0.3)),
                  ),
                  child: Row(
                    children: [
                      Icon(
                        Icons.error_outline,
                        color: Colors.red,
                        size: 16,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          audioProvider.errorMessage!,
                          style: TextStyle(
                            fontSize: 12,
                            color: Colors.red,
                          ),
                        ),
                      ),
                      IconButton(
                        icon: Icon(Icons.close, size: 16, color: Colors.red),
                        onPressed: audioProvider.clearError,
                        padding: EdgeInsets.zero,
                        constraints: BoxConstraints(minWidth: 20, minHeight: 20),
                      ),
                    ],
                  ),
                ),

              // Controls
              if (widget.showControls)
                Container(
                  margin: const EdgeInsets.only(top: 8),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      // Play/Pause/Stop button
                      IconButton(
                        icon: Icon(
                          audioProvider.isPlaying 
                            ? (audioProvider.isPaused ? Icons.play_arrow : Icons.pause)
                            : Icons.play_arrow,
                          color: themeProvider.currentTheme.primaryColor,
                        ),
                        onPressed: _handlePlayPause,
                      ),
                      
                      // Stop button
                      if (audioProvider.isPlaying || audioProvider.isPaused)
                        IconButton(
                          icon: Icon(
                            Icons.stop,
                            color: themeProvider.currentTheme.primaryColor,
                          ),
                          onPressed: _handleStop,
                        ),
                      
                      // Volume control
                      if (widget.showControls)
                        Expanded(
                          child: Slider(
                            value: audioProvider.volume,
                            onChanged: (value) => audioProvider.setVolume(value),
                            min: 0.0,
                            max: 1.0,
                            divisions: 10,
                            activeColor: themeProvider.currentTheme.primaryColor,
                            inactiveColor: themeProvider.currentTheme.dividerColor,
                          ),
                        ),
                      
                      // Volume icon
                      Icon(
                        audioProvider.volume > 0.5 
                          ? Icons.volume_up
                          : audioProvider.volume > 0.0 
                            ? Icons.volume_down
                            : Icons.volume_off,
                        color: themeProvider.currentTheme.primaryColor,
                        size: 16,
                      ),
                    ],
                  ),
                ),

              // Progress bar
              if (widget.showProgress && audioProvider.isPlaying)
                Container(
                  margin: const EdgeInsets.only(top: 8),
                  child: Row(
                    children: [
                      Text(
                        _formatDuration(audioProvider.currentPosition ?? Duration.zero),
                        style: TextStyle(
                          fontSize: 10,
                          color: themeProvider.currentTheme.textTheme.bodySmall?.color,
                        ),
                      ),
                      Expanded(
                        child: LinearProgressIndicator(
                          value: _calculateProgress(
                            audioProvider.currentPosition,
                            audioProvider.totalDuration,
                          ),
                          backgroundColor: themeProvider.currentTheme.dividerColor,
                          valueColor: AlwaysStoppedAnimation<Color>(
                            themeProvider.currentTheme.primaryColor,
                          ),
                        ),
                      ),
                      Text(
                        _formatDuration(audioProvider.totalDuration ?? Duration.zero),
                        style: TextStyle(
                          fontSize: 10,
                          color: themeProvider.currentTheme.textTheme.bodySmall?.color,
                        ),
                      ),
                    ],
                  ),
                ),

              // Status indicator
              if (audioProvider.isPlaying)
                Container(
                  margin: const EdgeInsets.only(top: 8),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      SizedBox(
                        width: 12,
                        height: 12,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          valueColor: AlwaysStoppedAnimation<Color>(
                            themeProvider.currentTheme.primaryColor,
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Text(
                        audioProvider.isPaused ? 'Paused' : 'Playing...',
                        style: TextStyle(
                          fontSize: 12,
                          color: themeProvider.currentTheme.primaryColor,
                        ),
                      ),
                    ],
                  ),
                ),
            ],
          ),
        );
      },
    );
  }

  void _handlePlayPause() {
    final audioProvider = Provider.of<AudioPlayerProvider>(context, listen: false);
    
    if (audioProvider.isPlaying) {
      if (audioProvider.isPaused) {
        audioProvider.resumePlayback();
      } else {
        audioProvider.pausePlayback();
      }
    } else {
      // For now, we can't restart playback without audio data
      // This would need to be handled by the parent widget
      debugPrint('Cannot start playback without audio data');
    }
  }

  void _handleStop() {
    final audioProvider = Provider.of<AudioPlayerProvider>(context, listen: false);
    audioProvider.stopPlayback();
    
    if (widget.onPlaybackComplete != null) {
      widget.onPlaybackComplete!();
    }
  }

  double _calculateProgress(Duration? current, Duration? total) {
    if (current == null || total == null || total.inMilliseconds == 0) {
      return 0.0;
    }
    
    return (current.inMilliseconds / total.inMilliseconds).clamp(0.0, 1.0);
  }

  String _formatDuration(Duration duration) {
    final minutes = duration.inMinutes;
    final seconds = duration.inSeconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${seconds.toString().padLeft(2, '0')}';
  }
}