import React from 'react';
import { Outlet } from 'react-router-dom';
import { PublicNavbar } from './PublicNavbar';
import { PublicFooter } from './PublicFooter';

export const PublicLayout: React.FC = () => {
  return (
    <div className="public-site">
      <PublicNavbar />
      <main className="public-main" id="main-content">
        <Outlet />
      </main>
      <PublicFooter />
    </div>
  );
};
