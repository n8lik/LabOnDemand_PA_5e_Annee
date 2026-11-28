import React, { useCallback, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import 'boosted/dist/css/boosted.min.css'
import orangeCyberdefense from './assets/orange-cyberdefense.svg'

const statusLabels = { started: 'Allumée', stopped: 'Éteinte', suspended: 'Suspendue' }
async function request(path, payload) {
  const response = await fetch('/api/v1' + path, payload === undefined ? undefined : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  const result = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(typeof result?.detail === 'string' ? result.detail : 'Le serveur n’a pas pu traiter la requête.')
  }
  return result
}

function Status({ value }) {
  const color = value === 'started' ? 'success' : value === 'suspended' ? 'warning' : 'secondary'
  return <span className={`badge text-bg-${color}`}>{statusLabels[value] ?? value}</span>
}

function Metrics({ nodes }) {
  const items = [
    ['Machines virtuelles', nodes.length],
    ['VM allumées', nodes.filter((node) => node.status === 'started').length],
  ]
  return (
    <dl className="row g-3 mb-4">
      {items.map(([label, value]) => (
        <div className="col-12 col-sm-6" key={label}>
          <div className="card h-100 border">
            <div className="card-body">
              <dt className="fw-normal text-body-secondary">{label}</dt>
              <dd className="display-5 fw-bold mb-0">{value}</dd>
            </div>
          </div>
        </div>
      ))}
    </dl>
  )
}

function Operation({ templates, busy, onCancel, onRun }) {
  function submit(event) {
    event.preventDefault()
    const values = new FormData(event.currentTarget)
    onRun('/nodes', { name: values.get('name'), template_id: values.get('template') }, 'VM créée.')
  }
  return (
    <section className="card border mb-4" aria-labelledby="operation-title">
      <div className="card-body">
        <h2 id="operation-title" className="h4 mb-3">Créer une VM</h2>
        <form onSubmit={submit}>
          <fieldset disabled={busy}>
            <div className="row g-3">
              <div className="col-md-6">
                <label className="form-label" htmlFor="vm-name">Nom de la VM</label>
                <input id="vm-name" name="name" className="form-control" required maxLength="64" placeholder="FGT-DEMO-01" />
              </div>
              <div className="col-md-6">
                <label className="form-label" htmlFor="vm-template">Template</label>
                <select id="vm-template" name="template" className="form-select" required defaultValue="">
                  <option value="" disabled>Sélectionner un template</option>
                  {templates.map((template) => <option key={template.id} value={template.id}>{template.name}</option>)}
                </select>
              </div>
            </div>
            <div className="d-flex gap-2 mt-3">
              <button className="btn btn-primary" type="submit">Créer</button>
              <button className="btn btn-secondary" type="button" onClick={onCancel}>Annuler</button>
            </div>
          </fieldset>
        </form>
      </div>
    </section>
  )
}

function NodesTable({ nodes, busy, onPower, onExport }) {
  return nodes.length ? (
    <div className="table-responsive">
      <table className="table align-middle mb-0">
        <caption className="visually-hidden">Machines virtuelles GNS3</caption>
        <thead><tr><th scope="col">Machine</th><th scope="col">Type</th><th scope="col">État</th><th scope="col">Console</th><th scope="col" className="text-end">Actions</th></tr></thead>
        <tbody>{nodes.map((node) => (
          <tr key={node.id}>
            <th scope="row">{node.name}</th>
            <td>{node.type.toUpperCase()}</td>
            <td><Status value={node.status} /></td>
            <td>{node.console ?? '—'}</td>
            <td>
              <div className="d-flex flex-wrap justify-content-end gap-2">
                {['started', 'stopped'].includes(node.status) &&
                  <button type="button" className="btn btn-sm btn-secondary" disabled={busy} onClick={() => onPower(node)}>
                    {node.status === 'started' ? 'Arrêter' : 'Démarrer'}
                  </button>}
                <button type="button" className="btn btn-sm btn-secondary" disabled={busy || node.status !== 'stopped' || node.type !== 'qemu'} onClick={() => onExport(node)}>Exporter</button>
              </div>
            </td>
          </tr>
        ))}</tbody>
      </table>
    </div>
  ) : <p className="p-3 mb-0">Aucune VM dans le projet configuré.</p>
}

function App() {
  const [state, setState] = useState({ project: '', nodes: [], templates: [] })
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState(null)
  const [form, setForm] = useState(null)

  const load = useCallback(async () => {
    setLoading(true)
    const [nodes, templates] = await Promise.allSettled([
      request('/nodes'), request('/templates'),
    ])
    setState((previous) => ({
      project: nodes.value?.project ?? previous.project,
      nodes: nodes.value?.items ?? previous.nodes,
      templates: templates.value ?? previous.templates,
    }))
    setLoading(false)
    const failure = [nodes, templates].find((item) => item.status === 'rejected')
    if (failure) setNotice({ error: true, text: failure.reason.message })
  }, [])

  useEffect(() => { load() }, [load])

  async function run(path, payload, text) {
    setBusy(true)
    setNotice(null)
    try {
      await request(path, payload)
      setNotice({ text })
      setForm(null)
      await load()
    } catch (error) {
      setNotice({ error: true, text: error.message })
    } finally {
      setBusy(false)
    }
  }

  function power(node) {
    const action = node.status === 'started' ? 'stop' : 'start'
    if (action === 'stop' && !window.confirm(`Arrêter ${node.name} dans GNS3 ?`)) return
    run(`/nodes/${node.id}/power`, { action }, action === 'start' ? 'Démarrage demandé.' : 'Arrêt demandé.')
  }

  return (
    <div className="min-vh-100 bg-body-tertiary">
      <a href="#content" className="visually-hidden-focusable position-absolute bg-white p-2">Aller au contenu</a>
      <header className="navbar navbar-dark bg-dark">
        <div className="container-fluid flex-wrap justify-content-between gap-2 px-3 px-lg-4">
          <a className="navbar-brand d-flex align-items-center gap-2 gap-md-3 fw-bold m-0" href="/">
            <img src={orangeCyberdefense} alt="Orange Cyberdefense" width="159" height="24" />
            <span>Lab on Demand</span>
          </a>
          <a className="btn btn-sm btn-outline-light" href="/api/docs">Documentation API</a>
        </div>
      </header>

      <main className="container-xl py-4 py-lg-5" id="content">
        <div className="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-4">
          <div>
            {state.project && <p className="mb-1 fw-bold text-body-secondary">{state.project}</p>}
            <h1 className="display-5 mb-0">Gestion du lab</h1>
          </div>
          <button type="button" className="btn btn-secondary" disabled={loading || busy} onClick={() => { setNotice(null); load() }}>Actualiser</button>
        </div>

        <Metrics nodes={state.nodes} />

        {notice && <p className={`alert alert-${notice.error ? 'danger' : 'success'}`} role={notice.error ? 'alert' : 'status'}>{notice.text}</p>}
        {busy && <p className="alert alert-info" role="status">Opération en cours…</p>}

        {form && <Operation templates={state.templates} busy={busy} onCancel={() => setForm(null)} onRun={run} />}

        <section className="card border" aria-labelledby="section-title">
          <div className="card-body d-flex flex-wrap align-items-center justify-content-between gap-2">
            <h2 className="h4 mb-0" id="section-title">Machines virtuelles</h2>
            <button type="button" className="btn btn-primary btn-sm" disabled={busy || !state.templates.length} onClick={() => setForm(true)}>Créer une VM</button>
          </div>
          {loading ? <p className="px-3 pb-3 mb-0" role="status">Chargement…</p>
            : <NodesTable nodes={state.nodes} busy={busy} onPower={power}
              onExport={(node) => run(`/nodes/${node.id}/exports`, {}, 'Export enregistré dans Saves/Exports.')} />}
        </section>
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
