import { Gallery } from './pages/Gallery';

function App() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="border-b">
        <div className="flex h-16 items-center px-4 max-w-7xl mx-auto">
          <h1 className="text-xl font-bold tracking-tight">Screenshot Intelligence</h1>
        </div>
      </div>
      <div className="max-w-7xl mx-auto">
        <Gallery />
      </div>
    </div>
  )
}

export default App
