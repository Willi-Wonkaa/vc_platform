import React from 'react';

export function QRCodeView({ src }) {
  return <img className="personal-qr-image" src={src} alt="Личный QR-код" width={396} height={396} />;
}

export default function PersonalQR({ imageUrl }) {
  return <div className="card"><QRCodeView src={imageUrl} /></div>;
}
