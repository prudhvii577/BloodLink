import React from 'react';
import { PageHead } from '../../components/common/PageHead.jsx';
import { RequestForm } from '../../components/hospital/RequestForm.jsx';

export function NewRequest() {
  return <>
    <PageHead
      eyebrow="Hospital workspace"
      title="Post a blood request"
      description="Provide accurate details so donors can find your request."
    />
    <RequestForm />
  </>
}
