import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import 'boosted/dist/css/boosted.min.css'
import 'boosted/js/dist/dropdown'
import orangeCyberdefense from './assets/orange-cyberdefense.svg'
import Operation from './Operation'
import { request } from './api'

const states = {
  started: ['Allumée', 'success'],
  stopped: ['Éteinte', 'secondary'],
  suspended: ['Suspendue', 'warning'],
}
const messages = {
  create: 'Équipement créé.', delete: 'Équipement supprimé.', link: 'Lien créé.',
  start: 'Démarrage demandé.', stop: 'Arrêt demandé.',
}

function Row({ vm, select, busy, canLink }) {
  const [label, color] = states[vm.status] ?? [vm.status || 'Inconnu', 'secondary']
  return <tr>
    <th scope="row" className="text-break">{vm.name}
      <small className="d-block d-md-none fw-normal">{vm.node_type}</small>
    </th>
    <td className="d-none d-md-table-cell">{vm.node_type}</td>
    <td><span className={'badge text-bg-' + color}>{label}</span></td>
    <td className="text-end">
      <div className="dropdown">
        <button className="btn btn-sm btn-secondary dropdown-toggle" disabled={busy}
          data-bs-toggle="dropdown" aria-expanded="false" aria-label={'Actions pour ' + vm.name}>Actions</button>
        <div className="dropdown-menu dropdown-menu-end">
          <button className="dropdown-item" disabled={vm.status === 'started'} onClick={() => select('start')}>Allumer</button>
          <button className="dropdown-item" disabled={vm.status === 'stopped'} onClick={() => select('stop')}>Éteindre</button>
          <button className="dropdown-item" disabled={!canLink} onClick={() => select('link')}>Relier à un équipement</button>
          <hr className="dropdown-divider" />
          <button className="dropdown-item text-danger" onClick={() => select('delete')}>Supprimer</button>
        </div>
      </div>
    </td>
  </tr>
}

function App() {
  const [nodes, setNodes] = useState([])
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [operation, setOperation] = useState(null)
  const [query, setQuery] = useState('')

  async function refresh() {
    setBusy(true)
    setError('')
    try {
      setNodes(await request('list'))
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  useEffect(() => { refresh() }, [])

  function done() {
    setNotice(messages[operation.action])
    if (operation.action === 'create') setQuery('')
    setOperation(null)
    refresh()
  }
  const visible = nodes.filter(vm => vm.name.toLowerCase().includes(query.trim().toLowerCase()))
  return <>
      <header className="navbar navbar-dark bg-dark">
        <div className="container-fluid flex-wrap justify-content-between gap-2 px-3 px-lg-4">
          <a className="navbar-brand d-flex align-items-center gap-2 gap-md-3 fw-bold m-0" href="/">
            <img src={orangeCyberdefense} alt="Orange Cyberdefense" width="159" height="24" />
            <span>Lab on Demand</span>
          </a>
          <a className="btn btn-sm btn-outline-light" href="/api/docs">Documentation API</a>
        </div>
      </header>
    <main className="container-xxl py-4 py-lg-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h1 className="mb-1">Machines virtuelles</h1>
          <div className="text-body-secondary">Projet GNS3 · {nodes.length} équipements{nodes.some(n => !n.status) ? ' · États incomplets' : ' · ' + nodes.filter(n => n.status === 'started').length + ' en marche'}</div>
        </div>
        <button className="btn btn-primary" onClick={() => setOperation({ action: 'create' })} disabled={busy || !!error}>+ Créer une VM</button>
      </div>
      {notice && <div role="status" className="alert alert-success">{notice}</div>}
      {error && <div role="alert" className="alert alert-danger">Liste indisponible. {error}</div>}
      <div className="d-flex gap-2 justify-content-between mb-3">
        <div className="col-md-5 flex-shrink-1">
          <input type="search" className="form-control" placeholder="Rechercher par nom" aria-label="Rechercher par nom"
            value={query} onChange={e => setQuery(e.target.value)} />
        </div>
        <button className="btn btn-secondary" disabled={busy} onClick={() => { setNotice(''); refresh() }}>Actualiser</button>
      </div>
      <table className="table table-hover align-middle" aria-label="Équipements GNS3" aria-busy={busy}>
        <thead className="table-dark"><tr>
          <th>Nom</th><th className="d-none d-md-table-cell">Type</th><th>État</th><th className="text-end">Actions</th>
        </tr></thead>
        <tbody>
          {visible.map(vm => <Row key={vm.node_id} vm={vm} busy={busy || !!error} canLink={nodes.length > 1}
            select={action => setOperation({ action, vm })} />)}
          {!visible.length && !error && <tr><td className="text-center py-5" colSpan="4">
            {busy ? 'Chargement…' : nodes.length ? 'Aucun résultat.' : 'Aucun équipement dans ce projet.'}
          </td></tr>}
        </tbody>
      </table>
    </main>
    {operation && <Operation {...operation} nodes={nodes} close={() => setOperation(null)} done={done} />}
  </>
}

createRoot(document.getElementById('root')).render(<App />)
