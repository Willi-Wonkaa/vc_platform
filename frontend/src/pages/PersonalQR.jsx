import React from 'react';

export function PersonalQRModal({ imageUrl }) {
  return <img className="personal-qr-image" src={imageUrl} alt="Личный QR-код" width={396} height={396} />;
}

export default function PersonalQR({ imageUrl }) {
  return <div className="card"><PersonalQRModal imageUrl={imageUrl} /></div>;
}
