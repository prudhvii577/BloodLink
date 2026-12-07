import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiDroplet, FiArrowRight } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { Failure } from '../common/Feedback.jsx';
import { Choice } from '../common/Choice.jsx';
import { apiFetch, saveTokens } from '../../services/api.js';
import { groups, today } from '../../utils/format.js';

export function AuthForm({ register = false }) {
  const { refresh } = useAuth(), navigate = useNavigate();
  const [values, setValues] = useState({
    username: '',
    password: '',
    user_type: 'donor',
    city: '',
    blood_group: '',
    last_donation: '',
    hospital_name: '',
    email: '',
    phone: ''
  }), [error, setError] = useState(null), [busy, setBusy] = useState(false);
  const set = (k, v) => setValues(o => ({ ...o, [k]: v }));
  const field = (k, label, type = 'text', required = true) => <label>
    {label}
    <input
      type={type}
      required={required}
      value={values[k]}
      onChange={e => set(k, e.target.value)}
      {...(k === 'last_donation' ? { max: today() } : {})}
    />
  </label>;
  async function submit(e) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (register) {
        const body = { ...values };
        if (!body.last_donation) delete body.last_donation;
        if (body.user_type === 'hospital') {
          delete body.blood_group;
          delete body.last_donation;
        } else delete body.hospital_name;
        await apiFetch('/api/users/register/', { method: 'POST', body });
        navigate('/login');
      } else {
        const tokens = await apiFetch('/api/users/login/', { method: 'POST', body: { username: values.username, password: values.password } });
        saveTokens(tokens);
        const u = await refresh();
        navigate(u?.user_type === 'hospital' ? '/hospital' : '/requests');
      }
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  return <div className="authwrap">
    <div className="authintro">
      <FiDroplet />
      <h1>
        {register ? 'Be part of something meaningful.' : 'Welcome back.'}
      </h1>
      <p>One connection can make a difference.</p>
      <small>BloodLink educational demo</small>
    </div>
    <form className="panel authform" onSubmit={submit}>
      <h2>
        {register ? 'Create your account' : 'Log in to BloodLink'}
      </h2>
      {register && <Choice
        label="Account type"
        value={values.user_type}
        onChange={v => set('user_type', v)}
        options={['donor', 'hospital']}
        all={null} /
      >}
      {field('username', 'Username')}
      {field('password', 'Password', 'password')}
      {register && <>
        {field('city', 'City')}
        {values.user_type === 'donor'
          ? <>
            <Choice
              label="Blood group"
              value={values.blood_group}
              onChange={v => set('blood_group', v)}
              options={groups}
              all="Select blood group"
            />
            {field('last_donation', 'Last donation (optional)', 'date', false)}
          </>
          : field('hospital_name', 'Hospital name')}
        {field('email', 'Email (optional)', 'email', false)}
        {field('phone', 'Phone (optional)', 'tel', false)}
      </>}
      {error && <Failure error={error} />}
      <button disabled={busy} className="button">{busy ? 'Please wait…' : register ? 'Create account' : 'Log in'} <FiArrowRight /></button>
      <p>{register ? 'Already have an account?' : 'New to BloodLink?'} <Link to={register ? '/login' : '/register'}>
        {register ? 'Log in' : 'Register'}
      </Link></p>
      {!register && <div className="demo">Demo accounts: Ananya, Rahul, Meera<br />Password: secret123</div>}
    </form>
  </div>
}
