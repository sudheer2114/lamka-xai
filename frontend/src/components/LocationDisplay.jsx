import { MapPin } from 'lucide-react';

function LocationDisplay({ location }) {
  if (!location) {
    return (
      <div className="flex items-center gap-1.5 text-xs text-slate-500">
        <MapPin className="w-3.5 h-3.5" />
        <span>Detecting location...</span>
      </div>
    );
  }

  const displayLocation = [location.city, location.state]
    .filter(Boolean)
    .join(', ');

  return (
    <div className="flex items-center gap-1.5 text-xs text-slate-400 bg-slate-800/50 px-2.5 py-1.5 rounded-lg">
      <MapPin className="w-3.5 h-3.5 text-green-400" />
      <span>{displayLocation || 'India'}</span>
    </div>
  );
}

export default LocationDisplay;
