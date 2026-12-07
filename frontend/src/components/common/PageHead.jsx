import React from 'react';

export function PageHead({ eyebrow, title, description, action }) {
  return <div className="pagehead">
    <div>
      <div className="eyebrow">
        {eyebrow}
      </div>
      <h1>
        {title}
      </h1>
      <p>
        {description}
      </p>
    </div>
    {action}
  </div>
}
