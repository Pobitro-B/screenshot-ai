import { getImageUrl } from '../api';
import { Maximize2, Calendar, Tag, Trash2 } from 'lucide-react';
import { cn } from '../lib/utils';

export function ScreenshotCard({ screenshot, onClick, onDelete }) {
    return (
        <div
            className="group relative break-inside-avoid mb-4 rounded-xl border bg-card text-card-foreground shadow-sm hover:shadow-lg transition-all duration-300 overflow-hidden cursor-pointer"
            onClick={onClick}
        >
            <div className="relative aspect-auto">
                <img
                    src={getImageUrl(screenshot.file_path)}
                    alt={screenshot.filename}
                    loading="lazy"
                    className="w-full object-cover"
                />
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center gap-2">
                    <Maximize2 className="text-white w-8 h-8 hover:scale-110 transition-transform" />
                    <button
                        onClick={(e) => {
                            e.stopPropagation();
                            onDelete && onDelete(screenshot.id);
                        }}
                        className="p-2 bg-red-500/80 hover:bg-red-600 rounded-full text-white transition-colors"
                        title="Delete"
                    >
                        <Trash2 className="w-5 h-5" />
                    </button>
                </div>
            </div>

            <div className="p-4 space-y-2">
                <div className="flex items-start justify-between">
                    <h3 className="font-semibold text-sm truncate pr-2" title={screenshot.filename}>
                        {screenshot.filename}
                    </h3>
                    <span className={cn(
                        "px-2 py-0.5 rounded-full text-xs font-medium",
                        screenshot.category === "Code / Errors" && "bg-red-100 text-red-800",
                        screenshot.category === "Study Notes" && "bg-blue-100 text-blue-800",
                        screenshot.category === "Events / Posters" && "bg-purple-100 text-purple-800",
                        screenshot.category === "Receipts / Payments" && "bg-green-100 text-green-800",
                        screenshot.category === "Uncategorized" && "bg-gray-100 text-gray-800"
                    )}>
                        {screenshot.category}
                    </span>
                </div>

                {screenshot.ocr_text && (
                    <p className="text-xs text-muted-foreground line-clamp-2">
                        {screenshot.ocr_text}
                    </p>
                )}

                <div className="flex items-center text-xs text-muted-foreground pt-2 border-t">
                    <Calendar className="w-3 h-3 mr-1" />
                    {new Date(screenshot.created_at).toLocaleDateString()}
                    {!screenshot.is_processed && (
                        <span className="ml-auto flex items-center text-yellow-600 animate-pulse">
                            <span className="w-2 h-2 rounded-full bg-yellow-600 mr-1" />
                            Processing...
                        </span>
                    )}
                </div>
            </div>
        </div>
    );
}
