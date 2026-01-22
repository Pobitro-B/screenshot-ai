import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000',
});

export const fetchScreenshots = async () => {
    const response = await api.get('/api/screenshots');
    return response.data;
};

export const uploadScreenshot = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const deleteScreenshot = async (id) => {
    await api.delete(`/api/screenshots/${id}`);
};

export const getImageUrl = (filePath) => {
    // Assuming file_path is absolute or relative, we need to map it to the static mount
    // For local dev, we mounted root at /images
    // absolute path: C:\Users\...\GitHub\screenshot-ai\test_screenshots\foo.png
    // We need to strip the root and prepend /images/
    // But for simplicity in this MVP, let's assume valid relative path or handle it.

    // Quick fix for the MVP: just use the filename if it's in the root/test_screenshots
    // Since we mounted "." at "/images", we can access via /images/path/to/file

    // We need to convert absolute path to relative to project root.
    // This is tricky from browser.

    // Better approach: The backend should return a served URL.
    // For now, let's try to construct it if we know the relative path.
    // If the file is in `test_screenshots/image.png`, and we serve `.` at `/images`
    // Then URL is `/images/test_screenshots/image.png`

    // Let's assume the backend returns 'file_path' which is absolute.
    // We'll simplisticly handle it.

    const projectRoot = "c:/Users/Pobitro Bhattacharya/Documents/GitHub/screenshot-ai/";
    const relativePath = filePath.replace(/\\/g, '/').replace(projectRoot.replace(/\\/g, '/'), '');
    // If projectRoot not in path(e.g.different drive), this fails.
    // But for this user env it should work.

    // Actually, simpler: just map the filename if we know where they are.
    // But watcher creates them in `test_screenshots` by default.

    // Let's try to just use string manipulation.
    const parts = filePath.split(/[/\\]/);
    const filename = parts[parts.length - 1];
    const parent = parts[parts.length - 2];

    if (parent === 'test_screenshots') {
        return `http://localhost:8000/images/test_screenshots/${filename}`;
    }
    return `http://localhost:8000/images/${filename}`;
};
