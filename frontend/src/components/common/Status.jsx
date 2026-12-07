import React from 'react';

export function Status({ value }) {
  return <span className={'badge ' + value}>
    {value}
  </span>
}
