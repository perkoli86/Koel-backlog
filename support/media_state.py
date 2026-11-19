def read_audio_state(driver):
    return driver.execute_script("""
        const audio = document.querySelector('audio');
        if (!audio) return null;

        return {
            paused: audio.paused,
            currentTime: audio.currentTime,
            duration: Number.isFinite(audio.duration)
                ? audio.duration
                : null,
            readyState: audio.readyState,
            ended: audio.ended,
            errorCode: audio.error ? audio.error.code : null
        };
    """)
