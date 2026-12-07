import React from 'react';
import { Link } from 'react-router-dom';
import { PageHead } from '../../components/common/PageHead.jsx';

export function NotFound() {
  return <>
    <PageHead
      eyebrow="404"
      title="Page not found"
      description="This page is unavailable."
    />
    <Link className="button" to="/requests">Return to requests</Link>
  </>;
}
