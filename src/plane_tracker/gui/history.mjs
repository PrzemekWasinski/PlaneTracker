export function historySeries(points, field) {
    const pointsByTimestamp = new Map();
    for (const point of points) {
        if (Number.isFinite(point.timestamp)) {
            pointsByTimestamp.set(point.timestamp, point);
        }
    }

    const ordered = [...pointsByTimestamp.values()];
    ordered.sort((left, right) => left.timestamp - right.timestamp);

    const values = [];
    const numbers = [];
    for (const point of ordered) {
        if (Number.isFinite(point[field])) {
            values.push(point);
            numbers.push(point[field]);
        } else if (field === 'hits') {
            //Plot zero hits for missing rate samples
            values.push({...point, hits: 0});
            numbers.push(0);
        }
    }

    let min = Math.min(0, ...numbers);
    let max = Math.max(1, ...numbers);
    if (field === 'altitude' && numbers.length > 0) {
        min = Math.min(...numbers);
        max = Math.max(...numbers);
    }

    const start = values[0]?.timestamp ?? 0;
    const last = values.at(-1)?.timestamp ?? start;
    const end = Math.max(last, start + 60);
    const segments = values.length > 0 ? [values] : [];
    return {points: values, segments, start, end, min, max};
}


export function visibleHistory(points, clearedAt) {
    if (clearedAt > 0) {
        return points.filter(point => point.timestamp > clearedAt);
    }
    return points;
}
