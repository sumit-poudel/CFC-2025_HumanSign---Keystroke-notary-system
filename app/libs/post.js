// ============================================
// Keystroke Dynamics Feature Extractor
// ============================================

/**
 * Converts keystroke event data to ML model features
 * @param {Object} metadata - The metadata.json object
 * @returns {Object} Feature object ready for API POST request
 */
function extractKeystrokeFeatures(metadata) {
    const events = metadata.events;
    const features = {};

    // Group events by key
    const keyEvents = {};

    events.forEach(event => {
        // Only process keyboard press/release events
        if (event.type !== 'keydown' && event.type !== 'keyup') return;

        const key = String(event?.data?.key ?? event?.data?.code ?? 'Unknown');
        if (!keyEvents[key]) {
            keyEvents[key] = { keydown: [], keyup: [] };
        }
        // Guard initialize array for this event type
        if (!Array.isArray(keyEvents[key][event.type])) {
            keyEvents[key][event.type] = [];
        }
        keyEvents[key][event.type].push(event);
    });

    // Calculate Hold Time (H) for each key
    // H = time between keydown and keyup for same key
    Object.keys(keyEvents).forEach(key => {
        const downs = keyEvents[key].keydown || [];
        const ups = keyEvents[key].keyup || [];

        if (downs.length > 0 && ups.length > 0) {
            // Match each keydown with its corresponding keyup
            const holdTimes = [];
            for (let i = 0; i < Math.min(downs.length, ups.length); i++) {
                const holdTime = (ups[i].timestamp - downs[i].timestamp) / 1000; // Convert to seconds
                holdTimes.push(holdTime);
            }

            // Average hold time for this key
            const avgHold = holdTimes.reduce((a, b) => a + b, 0) / holdTimes.length;
            features[`H.${key}`] = parseFloat(avgHold.toFixed(4));
        }
    });

    // Calculate DD (Down-Down) and UD (Up-Down) times
    // DD = time from keydown of key1 to keydown of key2
    // UD = time from keyup of key1 to keydown of key2

    const keydownEvents = events.filter(e => e.type === 'keydown');
    const keyupEvents = events.filter(e => e.type === 'keyup');

    // DD times (Down-Down)
    for (let i = 0; i < keydownEvents.length - 1; i++) {
        const key1 = keydownEvents[i].data.key;
        const key2 = keydownEvents[i + 1].data.key;
        const ddTime = (keydownEvents[i + 1].timestamp - keydownEvents[i].timestamp) / 1000;

        features[`DD.${key1}.${key2}`] = parseFloat(ddTime.toFixed(4));
    }

    // UD times (Up-Down)
    for (let i = 0; i < keyupEvents.length; i++) {
        const key1 = keyupEvents[i].data.key;

        // Find next keydown event after this keyup
        const nextKeydown = keydownEvents.find(kd => kd.timestamp > keyupEvents[i].timestamp);

        if (nextKeydown) {
            const key2 = nextKeydown.data.key;
            const udTime = (nextKeydown.timestamp - keyupEvents[i].timestamp) / 1000;
            features[`UD.${key1}.${key2}`] = parseFloat(udTime.toFixed(4));
        }
    }

    return features;
}

/**
 * Maps extracted features to the exact format expected by the model
 * @param {Object} extractedFeatures - Features from extractKeystrokeFeatures
 * @param {Array} requiredFeatures - List of features the model expects
 * @returns {Object} Formatted feature object
 */
function mapToModelFeatures(extractedFeatures, requiredFeatures) {
    const modelInput = {};

    requiredFeatures.forEach(feature => {
        // Try to find matching feature or use 0 as default
        modelInput[feature] = extractedFeatures[feature] || 0;
    });

    return modelInput;
}

/**
 * Main function to create API request payload
 * @param {Object} metadata - The metadata.json object
 * @returns {Array} Array with single feature object (API expects array)
 */
function createAPIPayload(metadata) {
    // Required features from your model
    const requiredFeatures = [
        'H.period', 'DD.period.t', 'UD.period.t', 'H.t', 'DD.t.i', 'UD.t.i',
        'H.i', 'DD.i', 'UD.i', 'DD.e', 'UD.e', 'H.e', 'DD.five', 'UD.five',
        'H.five', 'DD.Shift.r', 'UD.Shift.r', 'H.Shift.r', 'DD.o', 'UD.o',
        'H.o', 'DD.a', 'UD.a', 'H.a', 'DD.n', 'UD.n', 'H.n', 'DD.l', 'UD.l',
        'H.l', 'DD.Return', 'UD.Return', 'H.Return', 'DD.i.e', 'UD.i.e',
        'DD.e.five', 'UD.e.five', 'DD.five.Shift.r', 'UD.five.Shift.r',
        'DD.Shift.r.o', 'UD.Shift.r.o', 'DD.o.a', 'UD.o.a', 'DD.a.n', 'UD.a.n',
        'DD.n.l', 'UD.n.l', 'DD.l.Return', 'UD.l.Return'
    ];

    // Extract features from metadata
    const extracted = extractKeystrokeFeatures(metadata);

    // Map to model format
    const modelInput = mapToModelFeatures(extracted, requiredFeatures);

    // Return as array (API expects array of objects)
    return [modelInput];
}

/**
 * Make POST request to Flask API
 * @param {Object} metadata - The metadata.json object
 * @param {string} apiUrl - Flask API endpoint URL
 * @returns {Promise} API response
 */
async function predictFromKeystroke(metadata, apiUrl = 'http://127.0.0.1:8000/predict') {
    const payload = createAPIPayload(metadata);
    console.log(payload);

    try {
        const response = await fetch(apiUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        const result = await response.json();
        return result;
    } catch (error) {
        console.error('Prediction error:', error);
        throw error;
    }
}

// ============================================
// USAGE EXAMPLE
// ============================================

// Example 1: Load from file and predict
async function example1() {
    // Load your metadata.json
    const response = await fetch('metadata.json');
    const metadata = await response.json();

    // Make prediction
    const result = await predictFromKeystroke(metadata);
    console.log('Prediction result:', result);
}

// Example 2: Use with metadata object directly
async function example2(metadataObject) {
    const payload = createAPIPayload(metadataObject);
    console.log('Generated payload:', JSON.stringify(payload, null, 2));

    // Send to API
    const result = await predictFromKeystroke(metadataObject);
    return result;
}

// Example 3: Just generate the JSON payload without sending
function example3(metadataObject) {
    const payload = createAPIPayload(metadataObject);
    console.log('JSON for POST request:');
    console.log(JSON.stringify(payload, null, 2));
    return payload;
}

// Export functions
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        extractKeystrokeFeatures,
        mapToModelFeatures,
        createAPIPayload,
        predictFromKeystroke
    };
}