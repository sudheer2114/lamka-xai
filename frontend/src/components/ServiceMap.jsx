import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { useMemo } from 'react';

// Fix Leaflet default icon issue
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});
L.Marker.prototype.options.icon = DefaultIcon;

export default function ServiceMap({ userLocation }) {
    // Default to Hyderabad if no location
    const center = userLocation ? [userLocation.lat, userLocation.lng] : [17.3850, 78.4867];

    // Mock service centers around the user
    const serviceCenters = useMemo(() => {
        const baseLat = center[0];
        const baseLng = center[1];

        return [
            { id: 1, name: "MeeSeva Center - Main Road", lat: baseLat + 0.002, lng: baseLng + 0.002, type: "MeeSeva" },
            { id: 2, name: "E-Seva Govt Office", lat: baseLat - 0.003, lng: baseLng + 0.001, type: "Govt Office" },
            { id: 3, name: "Common Service Center (CSC)", lat: baseLat + 0.001, lng: baseLng - 0.004, type: "CSC" },
            { id: 4, name: "Aadhaar Enrollment Center", lat: baseLat - 0.002, lng: baseLng - 0.002, type: "Aadhaar" },
        ];
    }, [center]);

    return (
        <div className="h-full w-full rounded-xl overflow-hidden border border-slate-700 relative z-0">
            <MapContainer
                center={center}
                zoom={14}
                style={{ height: '100%', width: '100%' }}
                scrollWheelZoom={false}
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                {/* User Location Marker */}
                <Marker position={center}>
                    <Popup>
                        <div className="text-slate-900 font-bold">You are here</div>
                    </Popup>
                </Marker>

                {/* Service Centers */}
                {serviceCenters.map(center => (
                    <Marker key={center.id} position={[center.lat, center.lng]}>
                        <Popup>
                            <div className="min-w-[150px]">
                                <h3 className="font-bold text-slate-800">{center.name}</h3>
                                <span className="text-xs bg-blue-100 text-blue-800 px-2 py-0.5 rounded-full border border-blue-200">
                                    {center.type}
                                </span>
                                <p className="text-xs text-slate-500 mt-1">Open: 9:00 AM - 5:00 PM</p>
                                <button className="text-xs text-blue-600 underline mt-1">Get Directions</button>
                            </div>
                        </Popup>
                    </Marker>
                ))}
            </MapContainer>

            <div className="absolute bottom-4 left-4 z-[400] bg-white/90 p-2 rounded-lg shadow-lg text-xs text-slate-600">
                <div className="font-bold mb-1 text-slate-800">Legend</div>
                <div className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-blue-500"></span> Service Centers
                </div>
                <div className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-blue-500"></span> You
                </div>
            </div>
        </div>
    );
}
