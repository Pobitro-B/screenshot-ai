import { useEffect, useState, useRef } from 'react';
import { fetchScreenshots, uploadScreenshot, getImageUrl, deleteScreenshot } from '../api';
import { ScreenshotCard } from '../components/ScreenshotCard';
import { Loader2, UploadCloud, X } from 'lucide-react';

function ImageModal({ screenshot, onClose }) {
    if (!screenshot) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4" onClick={onClose}>
            <div className="relative max-w-5xl w-full max-h-[90vh] bg-background rounded-lg shadow-2xl overflow-hidden flex flex-col" onClick={e => e.stopPropagation()}>
                <div className="flex items-center justify-between p-4 border-b">
                    <div>
                        <h2 className="text-lg font-semibold">{screenshot.filename}</h2>
                        <p className="text-sm text-muted-foreground">{screenshot.category}</p>
                    </div>
                    <button onClick={onClose} className="p-1 hover:bg-muted rounded-full">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                <div className="flex-1 overflow-auto bg-muted/20 p-4 flex items-center justify-center">
                    <img
                        src={getImageUrl(screenshot.file_path)}
                        alt={screenshot.filename}
                        className="max-w-full max-h-full object-contain shadow-md"
                    />
                </div>

                {screenshot.ocr_text && (
                    <div className="p-4 border-t bg-muted/10 max-h-48 overflow-y-auto">
                        <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-1">Extracted Text</h3>
                        <p className="text-sm font-mono whitespace-pre-wrap text-foreground/80">{screenshot.ocr_text}</p>
                    </div>
                )}
            </div>
        </div>
    );
}

function DropZone({ onDrop }) {
    const [isDragging, setIsDragging] = useState(false);
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            onDrop(e.dataTransfer.files[0]);
            e.dataTransfer.clearData();
        }
    };

    const handleClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileChange = (e) => {
        if (e.target.files && e.target.files.length > 0) {
            onDrop(e.target.files[0]);
        }
    };

    return (
        <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={handleClick}
            className={`border-2 border-dashed rounded-lg p-8 mb-8 text-center transition-colors cursor-pointer ${isDragging ? 'border-primary bg-primary/10' : 'border-muted-foreground/25 hover:border-primary/50'
                }`}
        >
            <input
                type="file"
                ref={fileInputRef}
                className="hidden"
                accept="image/png, image/jpeg, image/jpg"
                onChange={handleFileChange}
            />
            <div className="flex flex-col items-center justify-center gap-2 pointer-events-none">
                <UploadCloud className="w-10 h-10 text-muted-foreground" />
                <p className="text-sm text-muted-foreground">
                    {isDragging ? "Drop screenshot here..." : "Click to browse or drag & drop a screenshot here"}
                </p>
            </div>
        </div>
    );
}

export function Gallery() {
    const [screenshots, setScreenshots] = useState([]);
    const [selectedScreenshot, setSelectedScreenshot] = useState(null);
    const [loading, setLoading] = useState(true);
    const [selectedCategory, setSelectedCategory] = useState("All");

    useEffect(() => {
        loadScreenshots();
        const interval = setInterval(loadScreenshots, 5000); // Poll for updates
        return () => clearInterval(interval);
    }, []);

    const loadScreenshots = async () => {
        try {
            const data = await fetchScreenshots();
            setScreenshots(data);
        } catch (error) {
            console.error("Failed to fetch screenshots", error);
        } finally {
            setLoading(false);
        }
    };

    const handleUpload = async (file) => {
        try {
            setLoading(true);
            await uploadScreenshot(file);
            setTimeout(loadScreenshots, 2000);
        } catch (error) {
            console.error("Upload failed", error);
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (id) => {
        if (confirm("Are you sure you want to delete this screenshot?")) {
            try {
                await deleteScreenshot(id);
                setScreenshots(prev => prev.filter(s => s.id !== id));
            } catch (error) {
                console.error("Delete failed", error);
            }
        }
    };

    const filteredScreenshots = selectedCategory === "All"
        ? screenshots
        : screenshots.filter(s => s.category === selectedCategory);

    const categories = ["All", "Code / Errors", "Receipts / Payments", "Events / Posters", "Chat Conversations", "Study Notes", "Shopping / Products", "Uncategorized"];

    if (loading && screenshots.length === 0) {
        return (
            <div className="flex h-[50vh] items-center justify-center">
                <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </div>
        );
    }

    return (
        <div className="p-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">Gallery</h1>
                    <p className="text-muted-foreground">Your intelligent screenshot collection.</p>
                </div>

                <div className="flex overflow-x-auto pb-2 gap-2 max-w-full no-scrollbar">
                    {categories.map(cat => (
                        <button
                            key={cat}
                            onClick={() => setSelectedCategory(cat)}
                            className={`px-3 py-1.5 rounded-full text-sm font-medium whitespace-nowrap transition-colors ${selectedCategory === cat
                                ? "bg-primary text-primary-foreground"
                                : "bg-muted hover:bg-muted/80 text-muted-foreground"
                                }`}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            </div>

            <DropZone onDrop={handleUpload} />

            <div className="columns-1 md:columns-2 lg:columns-3 xl:columns-4 gap-4 space-y-4">
                {filteredScreenshots.map((s) => (
                    <ScreenshotCard
                        key={s.id}
                        screenshot={s}
                        onClick={() => setSelectedScreenshot(s)}
                        onDelete={handleDelete}
                    />
                ))}

                {filteredScreenshots.length === 0 && (
                    <div className="col-span-full h-32 flex flex-col items-center justify-center">
                        <p className="text-muted-foreground">No screenshots found in this category.</p>
                    </div>
                )}
            </div>

            {selectedScreenshot && (
                <ImageModal screenshot={selectedScreenshot} onClose={() => setSelectedScreenshot(null)} />
            )}
        </div>
    );
}
