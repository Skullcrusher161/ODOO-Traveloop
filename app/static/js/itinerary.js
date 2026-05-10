/**
 * ═══════════════════════════════════════════════════════════════════════
 * TRAVELOOP — Itinerary Management System
 * Interactive trip builder with drag-and-drop, real-time updates, and
 * integrated budget tracking.
 * ═══════════════════════════════════════════════════════════════════════
 */

class ItineraryManager {
  constructor(containerId = '#itinerary-container') {
    this.container = document.querySelector(containerId);
    this.tripId = this.getTripIdFromDOM();
    this.stops = [];
    this.selectedStop = null;
    this.unsavedChanges = false;
    this.init();
  }

  /**
   * Initialize the itinerary manager
   */
  init() {
    this.attachEventListeners();
    this.loadStops();
    this.setupDragAndDrop();
    this.monitorUnsavedChanges();
  }

  /**
   * Get trip ID from data attribute or URL
   */
  getTripIdFromDOM() {
    const element = document.querySelector('[data-trip-id]');
    if (element) return element.dataset.tripId;
    
    const match = window.location.pathname.match(/trip\/(\d+)/);
    return match ? match[1] : null;
  }

  /**
   * Attach event listeners to DOM elements
   */
  attachEventListeners() {
    // Add stop button
    const addStopBtn = document.querySelector('#add-stop-btn');
    if (addStopBtn) {
      addStopBtn.addEventListener('click', () => this.showAddStopForm());
    }

    // Save trip button
    const saveTripBtn = document.querySelector('#save-trip-btn');
    if (saveTripBtn) {
      saveTripBtn.addEventListener('click', () => this.saveTrip());
    }

    // Delete trip button
    const deleteTripBtn = document.querySelector('#delete-trip-btn');
    if (deleteTripBtn) {
      deleteTripBtn.addEventListener('click', () => this.deleteTrip());
    }

    // Window beforeunload
    window.addEventListener('beforeunload', (e) => {
      if (this.unsavedChanges) {
        e.preventDefault();
        e.returnValue = '';
      }
    });
  }

  /**
   * Load stops from API or from page data
   */
  async loadStops() {
    try {
      if (!this.tripId) {
        console.log('No trip ID found - new trip mode');
        return;
      }

      const response = await fetch(`/api/trip/${this.tripId}/stops`);
      if (!response.ok) throw new Error('Failed to load stops');

      const data = await response.json();
      this.stops = data.stops || [];
      this.renderStops();
    } catch (error) {
      console.error('Error loading stops:', error);
      this.showNotification('Failed to load trip stops', 'error');
    }
  }

  /**
   * Render stops in the container
   */
  renderStops() {
    const stopsContainer = document.querySelector('#stops-list');
    if (!stopsContainer) return;

    stopsContainer.innerHTML = '';

    if (this.stops.length === 0) {
      stopsContainer.innerHTML = `
        <div class="empty-state text-center py-8">
          <p class="text-muted mb-3">No stops added yet</p>
          <button class="btn btn-sm btn-primary" id="add-first-stop">
            Add Your First Stop
          </button>
        </div>
      `;
      document.querySelector('#add-first-stop')?.addEventListener('click', 
        () => this.showAddStopForm());
      return;
    }

    this.stops.forEach((stop, index) => {
      const stopElement = this.createStopElement(stop, index);
      stopsContainer.appendChild(stopElement);
    });

    this.attachStopEventListeners();
  }

  /**
   * Create HTML element for a stop
   */
  createStopElement(stop, index) {
    const div = document.createElement('div');
    div.className = 'stop-card mb-3 p-4 border rounded-lg';
    div.dataset.stopId = stop.id;
    div.draggable = true;

    const dateRange = this.formatDateRange(stop.arrival_date, stop.departure_date);

    div.innerHTML = `
      <div class="d-flex justify-content-between align-items-start">
        <div class="flex-grow-1">
          <div class="d-flex align-items-center gap-2 mb-2">
            <span class="badge bg-sky text-white">${index + 1}</span>
            <h5 class="mb-0">${this.escapeHtml(stop.city_name)}</h5>
          </div>
          <p class="text-muted mb-2">${dateRange}</p>
          <p class="text-secondary mb-0">${this.escapeHtml(stop.notes || '')}</p>
          ${stop.budget > 0 ? `<p class="mt-2 fw-600">Budget: $${stop.budget.toFixed(2)}</p>` : ''}
        </div>
        <div class="stop-actions d-flex gap-2">
          <button class="btn btn-sm btn-outline-secondary edit-stop-btn" data-stop-id="${stop.id}">
            <i class="icon-edit"></i> Edit
          </button>
          <button class="btn btn-sm btn-outline-danger delete-stop-btn" data-stop-id="${stop.id}">
            <i class="icon-trash"></i>
          </button>
        </div>
      </div>
      <div class="mt-3 d-flex gap-2 flex-wrap">
        <button class="btn btn-xs btn-outline-primary show-activities-btn" data-stop-id="${stop.id}">
          Activities
        </button>
        <button class="btn btn-xs btn-outline-primary show-notes-btn" data-stop-id="${stop.id}">
          Notes
        </button>
        <button class="btn btn-xs btn-outline-primary show-checklist-btn" data-stop-id="${stop.id}">
          Checklist
        </button>
      </div>
    `;

    return div;
  }

  /**
   * Format date range for display
   */
  formatDateRange(arrivalDate, departureDate) {
    if (!arrivalDate) return 'No dates set';
    
    const arrival = new Date(arrivalDate).toLocaleDateString('en-US', 
      { month: 'short', day: 'numeric' });
    
    if (!departureDate) return `Arrival: ${arrival}`;
    
    const departure = new Date(departureDate).toLocaleDateString('en-US', 
      { month: 'short', day: 'numeric' });
    
    return `${arrival} → ${departure}`;
  }

  /**
   * Attach event listeners to stop cards
   */
  attachStopEventListeners() {
    document.querySelectorAll('.edit-stop-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const stopId = e.currentTarget.dataset.stopId;
        const stop = this.stops.find(s => s.id == stopId);
        this.showEditStopForm(stop);
      });
    });

    document.querySelectorAll('.delete-stop-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const stopId = e.currentTarget.dataset.stopId;
        this.deleteStop(stopId);
      });
    });

    document.querySelectorAll('.show-activities-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const stopId = e.currentTarget.dataset.stopId;
        this.showActivitiesPanel(stopId);
      });
    });

    document.querySelectorAll('.show-notes-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const stopId = e.currentTarget.dataset.stopId;
        this.showNotesPanel(stopId);
      });
    });

    document.querySelectorAll('.show-checklist-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const stopId = e.currentTarget.dataset.stopId;
        this.showChecklistPanel(stopId);
      });
    });
  }

  /**
   * Show add stop form modal
   */
  showAddStopForm() {
    const modal = this.createFormModal('add', null);
    document.body.appendChild(modal);
    this.showModal(modal);
  }

  /**
   * Show edit stop form modal
   */
  showEditStopForm(stop) {
    const modal = this.createFormModal('edit', stop);
    document.body.appendChild(modal);
    this.showModal(modal);
  }

  /**
   * Create form modal HTML
   */
  createFormModal(mode, stop) {
    const isEdit = mode === 'edit';
    const title = isEdit ? 'Edit Stop' : 'Add New Stop';
    const submitText = isEdit ? 'Update Stop' : 'Add Stop';

    const div = document.createElement('div');
    div.className = 'modal fade';
    div.innerHTML = `
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header border-bottom">
            <h5 class="modal-title">${title}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form id="stop-form" class="stop-form">
              <div class="mb-3">
                <label for="city-name" class="form-label">City Name *</label>
                <input type="text" class="form-control" id="city-name" 
                       value="${isEdit ? this.escapeHtml(stop.city_name) : ''}" 
                       placeholder="e.g., Paris, Tokyo, Barcelona" required>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="arrival-date" class="form-label">Arrival Date</label>
                  <input type="date" class="form-control" id="arrival-date"
                         value="${isEdit && stop.arrival_date ? stop.arrival_date.split('T')[0] : ''}">
                </div>
                <div class="col-md-6 mb-3">
                  <label for="departure-date" class="form-label">Departure Date</label>
                  <input type="date" class="form-control" id="departure-date"
                         value="${isEdit && stop.departure_date ? stop.departure_date.split('T')[0] : ''}">
                </div>
              </div>

              <div class="mb-3">
                <label for="stop-budget" class="form-label">Budget ($)</label>
                <input type="number" class="form-control" id="stop-budget" 
                       min="0" step="0.01" 
                       value="${isEdit ? stop.budget || 0 : 0}">
              </div>

              <div class="mb-3">
                <label for="stop-notes" class="form-label">Notes</label>
                <textarea class="form-control" id="stop-notes" rows="3" 
                          placeholder="Add any notes about this stop..."
                >${isEdit ? this.escapeHtml(stop.notes || '') : ''}</textarea>
              </div>

              ${isEdit ? `<input type="hidden" id="stop-id" value="${stop.id}">` : ''}
            </form>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button type="button" class="btn btn-primary" id="submit-stop-form">${submitText}</button>
          </div>
        </div>
      </div>
    `;

    const submitBtn = div.querySelector('#submit-stop-form');
    submitBtn.addEventListener('click', () => {
      this.handleStopFormSubmit(mode, div);
    });

    return div;
  }

  /**
   * Handle stop form submission
   */
  async handleStopFormSubmit(mode, modal) {
    const form = modal.querySelector('#stop-form');
    
    const stopData = {
      city_name: form.querySelector('#city-name').value.trim(),
      arrival_date: form.querySelector('#arrival-date').value || null,
      departure_date: form.querySelector('#departure-date').value || null,
      budget: parseFloat(form.querySelector('#stop-budget').value) || 0,
      notes: form.querySelector('#stop-notes').value.trim()
    };

    if (!stopData.city_name) {
      this.showNotification('City name is required', 'error');
      return;
    }

    try {
      if (mode === 'add') {
        stopData.trip_id = this.tripId;
        await this.addStop(stopData);
      } else {
        stopData.id = form.querySelector('#stop-id').value;
        await this.updateStop(stopData);
      }

      this.hideModal(modal);
      modal.remove();
      this.showNotification(`Stop ${mode === 'add' ? 'added' : 'updated'} successfully!`, 'success');
    } catch (error) {
      console.error('Error saving stop:', error);
      this.showNotification('Failed to save stop', 'error');
    }
  }

  /**
   * Add a new stop
   */
  async addStop(stopData) {
    const response = await fetch(`/api/trip/${this.tripId}/stops`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(stopData)
    });

    if (!response.ok) throw new Error('Failed to add stop');

    const data = await response.json();
    this.stops.push(data.stop);
    this.renderStops();
    this.unsavedChanges = true;
  }

  /**
   * Update an existing stop
   */
  async updateStop(stopData) {
    const response = await fetch(`/api/trip/${this.tripId}/stops/${stopData.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(stopData)
    });

    if (!response.ok) throw new Error('Failed to update stop');

    const data = await response.json();
    const index = this.stops.findIndex(s => s.id == stopData.id);
    if (index > -1) {
      this.stops[index] = data.stop;
    }
    this.renderStops();
    this.unsavedChanges = true;
  }

  /**
   * Delete a stop
   */
  async deleteStop(stopId) {
    if (!confirm('Are you sure you want to delete this stop?')) return;

    try {
      const response = await fetch(`/api/trip/${this.tripId}/stops/${stopId}`, {
        method: 'DELETE'
      });

      if (!response.ok) throw new Error('Failed to delete stop');

      this.stops = this.stops.filter(s => s.id != stopId);
      this.renderStops();
      this.showNotification('Stop deleted successfully', 'success');
      this.unsavedChanges = true;
    } catch (error) {
      console.error('Error deleting stop:', error);
      this.showNotification('Failed to delete stop', 'error');
    }
  }

  /**
   * Setup drag and drop functionality
   */
  setupDragAndDrop() {
    const container = document.querySelector('#stops-list');
    if (!container) return;

    let draggedElement = null;
    let draggedIndex = null;

    container.addEventListener('dragstart', (e) => {
      if (!e.target.classList.contains('stop-card')) return;
      draggedElement = e.target;
      draggedIndex = Array.from(container.children).indexOf(e.target);
      e.target.style.opacity = '0.5';
      e.dataTransfer.effectAllowed = 'move';
    });

    container.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.dataTransfer.dropEffect = 'move';
    });

    container.addEventListener('drop', (e) => {
      e.preventDefault();
      if (!draggedElement) return;

      const allCards = Array.from(container.querySelectorAll('.stop-card'));
      const targetCard = e.target.closest('.stop-card');
      if (!targetCard) return;

      const targetIndex = allCards.indexOf(targetCard);
      if (draggedIndex !== targetIndex) {
        this.reorderStops(draggedIndex, targetIndex);
      }
    });

    container.addEventListener('dragend', (e) => {
      if (draggedElement) {
        draggedElement.style.opacity = '1';
        draggedElement = null;
        draggedIndex = null;
      }
    });
  }

  /**
   * Reorder stops
   */
  reorderStops(fromIndex, toIndex) {
    const stop = this.stops.splice(fromIndex, 1)[0];
    this.stops.splice(toIndex, 0, stop);
    this.renderStops();
    this.unsavedChanges = true;
  }

  /**
   * Show activities panel for a stop
   */
  showActivitiesPanel(stopId) {
    const stop = this.stops.find(s => s.id == stopId);
    if (!stop) return;

    const panel = document.createElement('div');
    panel.className = 'modal fade';
    panel.innerHTML = `
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Activities in ${this.escapeHtml(stop.city_name)}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div id="activities-list" class="activities-list"></div>
            <button class="btn btn-primary mt-3" id="add-activity-btn">Add Activity</button>
          </div>
        </div>
      </div>
    `;

    document.body.appendChild(panel);
    this.showModal(panel);
  }

  /**
   * Show notes panel for a stop
   */
  showNotesPanel(stopId) {
    const stop = this.stops.find(s => s.id == stopId);
    if (!stop) return;

    const panel = document.createElement('div');
    panel.className = 'modal fade';
    panel.innerHTML = `
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Notes - ${this.escapeHtml(stop.city_name)}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <textarea class="form-control" id="stop-notes-textarea" rows="6" 
                      placeholder="Add your notes here...">${this.escapeHtml(stop.notes || '')}</textarea>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button type="button" class="btn btn-primary" id="save-notes-btn">Save Notes</button>
          </div>
        </div>
      </div>
    `;

    const saveBtn = panel.querySelector('#save-notes-btn');
    saveBtn.addEventListener('click', async () => {
      const notes = panel.querySelector('#stop-notes-textarea').value;
      await this.updateStop({ ...stop, notes });
      this.hideModal(panel);
      panel.remove();
    });

    document.body.appendChild(panel);
    this.showModal(panel);
  }

  /**
   * Show checklist panel for a stop
   */
  showChecklistPanel(stopId) {
    const panel = document.createElement('div');
    panel.className = 'modal fade';
    panel.innerHTML = `
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Packing Checklist</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div id="checklist-items"></div>
            <div class="input-group mt-3">
              <input type="text" class="form-control" id="new-item-input" placeholder="Add item...">
              <button class="btn btn-outline-primary" id="add-item-btn">Add</button>
            </div>
          </div>
        </div>
      </div>
    `;

    document.body.appendChild(panel);
    this.showModal(panel);
  }

  /**
   * Save trip
   */
  async saveTrip() {
    try {
      const tripData = {
        title: document.querySelector('#trip-title')?.value || 'Untitled Trip',
        description: document.querySelector('#trip-description')?.value || ''
      };

      if (!this.tripId) {
        // Create new trip
        const response = await fetch('/api/trips', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(tripData)
        });

        if (!response.ok) throw new Error('Failed to create trip');
        const data = await response.json();
        this.tripId = data.trip.id;
        window.history.pushState({}, '', `/trip/${this.tripId}`);
      }

      this.unsavedChanges = false;
      this.showNotification('Trip saved successfully!', 'success');
    } catch (error) {
      console.error('Error saving trip:', error);
      this.showNotification('Failed to save trip', 'error');
    }
  }

  /**
   * Delete trip
   */
  async deleteTrip() {
    if (!confirm('Are you sure you want to delete this entire trip? This cannot be undone.')) return;

    try {
      const response = await fetch(`/api/trips/${this.tripId}`, {
        method: 'DELETE'
      });

      if (!response.ok) throw new Error('Failed to delete trip');

      this.showNotification('Trip deleted successfully', 'success');
      setTimeout(() => {
        window.location.href = '/dashboard';
      }, 1000);
    } catch (error) {
      console.error('Error deleting trip:', error);
      this.showNotification('Failed to delete trip', 'error');
    }
  }

  /**
   * Monitor unsaved changes
   */
  monitorUnsavedChanges() {
    document.querySelectorAll('input, textarea, select').forEach(element => {
      element.addEventListener('change', () => {
        this.unsavedChanges = true;
      });
    });
  }

  /**
   * Show notification message
   */
  showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
      ${message}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alertDiv, container.firstChild);

    setTimeout(() => alertDiv.remove(), 5000);
  }

  /**
   * Show modal
   */
  showModal(modal) {
    const bootstrapModal = new bootstrap.Modal(modal);
    bootstrapModal.show();
  }

  /**
   * Hide modal
   */
  hideModal(modal) {
    const bootstrapModal = bootstrap.Modal.getInstance(modal);
    if (bootstrapModal) bootstrapModal.hide();
  }

  /**
   * Escape HTML special characters
   */
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  /**
   * Get total trip budget
   */
  getTotalBudget() {
    return this.stops.reduce((total, stop) => total + (stop.budget || 0), 0);
  }

  /**
   * Export trip to JSON
   */
  exportToJSON() {
    const tripData = {
      stops: this.stops,
      totalBudget: this.getTotalBudget(),
      exportDate: new Date().toISOString()
    };

    const dataStr = JSON.stringify(tripData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `itinerary-${new Date().getTime()}.json`;
    link.click();
  }
}

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  if (document.querySelector('#itinerary-container')) {
    window.itinerary = new ItineraryManager();
  }
});
