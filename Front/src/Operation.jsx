import React, { useEffect, useRef, useState } from 'react'
import { request } from './api'

const titles = {
  create: 'Créer une VM', link: 'Relier deux équipements', delete: 'Supprimer la VM',
  start: 'Allumer la VM', stop: 'Éteindre la VM',
}

function Numbers({ names, labels, min }) {
  return <div className="row g-2">
    {names.map((name, i) => <label key={name} className="col-6">
      {labels[i]}
      <input className="form-control mt-1" name={name} type="number" min={min} defaultValue="0" required />
    </label>)}
  </div>
}

function Ports({ side }) {
  return <Numbers names={[side + 'Adapter', side + 'Port']} labels={['Adaptateur', 'Port']} min={0} />
}

export default function Operation({ action, vm, nodes, close, done }) {
  const dialog = useRef(null)
  const [templates, setTemplates] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const creating = action === 'create'
  const deleting = action === 'delete'
  const linking = action === 'link'

  useEffect(() => {
    const element = dialog.current
    element.showModal()
    if (creating) request('list_templates').then(setTemplates).catch(e => setError(e.message))
    return () => element.close()
  }, [creating])

  async function submit(event) {
    event.preventDefault()
    const values = new FormData(event.currentTarget)
    const number = key => Number(values.get(key))
    const endpoint = (side, id) => ({
      node_id: id, adapter_number: number(side + 'Adapter'), port_number: number(side + 'Port'),
    })
    setBusy(true)
    setError('')
    try {
      if (creating) {
        await request('create', 'POST', {
          name: values.get('name').trim(), template_id: values.get('template'), x: number('x'), y: number('y'),
        })
      } else if (linking) {
        await request('link', 'POST', {
          source: endpoint('source', vm.node_id),
          destination: endpoint('destination', values.get('destination')),
        })
      } else {
        await request(action + '/' + encodeURIComponent(vm.node_id), deleting ? 'DELETE' : 'POST')
      }
      done()
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }

  return <dialog ref={dialog} className="border-0 p-4 col-11 col-md-7 col-xl-5"
    aria-labelledby="operation" onCancel={event => busy ? event.preventDefault() : close()}>
    <h2 id="operation" className="h3">{titles[action]}</h2>
    <form onSubmit={submit}>
      <fieldset disabled={busy} className="d-grid gap-3">
        {creating && <>
          <label>Nom de la VM
            <input className="form-control mt-1" name="name" required pattern=".*\S.*" />
          </label>
          <label>Modèle GNS3
            <select className="form-select mt-1" name="template" required defaultValue="">
              <option value="" disabled>{!templates ? 'Chargement…' : templates.length ? 'Choisir un modèle' : 'Aucun modèle disponible'}</option>
              {templates?.map(t => <option key={t.template_id} value={t.template_id}>{t.name} · {t.template_type}</option>)}
            </select>
          </label>
          <Numbers names={['x', 'y']} labels={['Position X', 'Position Y']} />
        </>}
        {linking && <>
          <strong>Source · {vm.name}</strong>
          <Ports side="source" />
          <label>Destination
            <select name="destination" className="form-select mt-1" required defaultValue="">
              <option value="" disabled>Choisir un équipement</option>
              {nodes.filter(n => n.node_id !== vm.node_id).map(n =>
                <option key={n.node_id} value={n.node_id}>{n.name}</option>)}
            </select>
          </label>
          <Ports side="destination" />
          <small>Les numéros commencent à 0. Vérifiez que les interfaces sont libres dans GNS3.</small>
        </>}
        {!creating && !linking && <div>
          <strong>{vm.name}</strong>
          {deleting && <p className="mt-2">La VM et ses liens seront supprimés définitivement, sans sauvegarde.</p>}
        </div>}
        {error && <div className="alert alert-danger" role="alert">{error}</div>}
        <div className="d-flex flex-wrap justify-content-end gap-2 mt-2">
          <button type="button" className="btn btn-secondary" onClick={close}>Annuler</button>
          <button className={deleting ? 'btn btn-danger' : 'btn btn-primary'} disabled={creating && !templates?.length}>
            {busy ? 'En cours…' : linking ? 'Créer le lien' : titles[action]}
          </button>
        </div>
      </fieldset>
    </form>
  </dialog>
}
