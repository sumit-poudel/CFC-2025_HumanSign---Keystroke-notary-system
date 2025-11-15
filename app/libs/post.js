export const predictFromKeystrokeAndPaste = async (metadata, manifest) => {
    const events = metadata.events;
    const holdTimes = [];   // H: keydown to keyup
    const ddTimes = [];     // DD: keydown to next keydown
    const udTimes = [];     // UD: keyup to next keydown
    let mlData = {
        H: [],
        DD: [],
        UD: []
    };

    const lastKeyDown = {}; // { key: timestamp }
    let previousDown = null;
    let previousUp = null;   // Track last keyup time

    for (const ev of events) {
        const ts = ev.timestamp;

        if (ev.type === "keydown") {
            // DD time (between this and previous key down)
            if (previousDown !== null) {
                ddTimes.push(ts - previousDown);
            }

            // UD time (between previous key up and this key down)
            if (previousUp !== null) {
                udTimes.push(ts - previousUp);
            }

            previousDown = ts;

            // store keydown for hold time calculation
            lastKeyDown[ev.data.key] = ts;
        }

        if (ev.type === "keyup") {
            const key = ev.data.key;

            if (lastKeyDown[key] != null) {
                const downTime = lastKeyDown[key];
                const hold = ts - downTime;        // H: hold time (down to up)

                holdTimes.push(hold);

                delete lastKeyDown[key];
            }

            // Track this keyup time for UD calculation
            previousUp = ts;
        }
    }

    mlData.H = holdTimes;
    mlData.DD = ddTimes;
    mlData.UD = udTimes;

    let pasteData = null;

    if (manifest.analysis.metrics.pasteEvents) {
        const pasteDatas = metadata.events.filter(ev => ev.type === "paste");
        console.log(pasteDatas)
        const requestBody = {
            texts: pasteDatas.map(ev => {
                // Get the text value and ensure it's a string
                const text = ev.data.pasteData;
                return String(text); // Convert to string explicitly
            })
        };
        console.log(requestBody);

        const pasteResponse = await fetch("http://127.0.0.1:5001/batch_predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(requestBody),
        });
        pasteData = await pasteResponse.json();
    }

    const result = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(mlData),
    });
    const data = await result.json();
    if (pasteData) {
        const combined = {
            ...data,
            ...pasteData
        }
        return combined;
    }
    return data;
}
