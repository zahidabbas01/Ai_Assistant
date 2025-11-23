"""
Planning Module - Appointment scheduling and resource allocation
Implements planning algorithms for optimal scheduling
"""

import networkx as nx
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import json
from heapq import heappush, heappop


class AppointmentPlanner:
    """
    Planning system for scheduling doctor appointments
    Uses search algorithms and constraint satisfaction
    """
    
    def __init__(self, doctors_hospitals_path: str = 'data/doctors_hospitals.json'):
        self.doctors_hospitals_path = doctors_hospitals_path
        self.hospitals = []
        self.doctors = []
        self.specialty_mapping = {}
        self.graph = nx.Graph()
        
        self._load_data()
        self._build_graph()
    
    def _load_data(self) -> None:
        """Load hospitals and doctors data"""
        try:
            with open(self.doctors_hospitals_path, 'r') as f:
                data = json.load(f)
                self.hospitals = data.get('hospitals', [])
                self.doctors = data.get('doctors', [])
                self.specialty_mapping = data.get('specialty_mapping', {})
            
            print(f"✓ Loaded {len(self.hospitals)} hospitals and {len(self.doctors)} doctors")
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def _build_graph(self) -> None:
        """Build graph for search algorithms"""
        # Add hospital nodes
        for hospital in self.hospitals:
            self.graph.add_node(
                f"H{hospital['id']}", 
                type='hospital',
                data=hospital
            )
        
        # Add doctor nodes
        for doctor in self.doctors:
            self.graph.add_node(
                f"D{doctor['id']}", 
                type='doctor',
                data=doctor
            )
            
            # Connect doctors to their hospitals
            hospital_id = doctor['hospital_id']
            self.graph.add_edge(
                f"D{doctor['id']}", 
                f"H{hospital_id}",
                weight=1
            )
    
    def find_suitable_doctors(self, disease: str, 
                            max_distance: float = None,
                            min_rating: float = 0.0) -> List[Dict]:
        """
        Find suitable doctors for a disease using search algorithm
        """
        # Get required specialties for the disease
        required_specialties = self.specialty_mapping.get(disease, ['General Medicine'])
        
        suitable_doctors = []
        
        for doctor in self.doctors:
            # Check specialty match
            if doctor['specialty'] not in required_specialties:
                continue
            
            # Check rating
            if doctor['rating'] < min_rating:
                continue
            
            # Get hospital information
            hospital = self._get_hospital_by_id(doctor['hospital_id'])
            if not hospital:
                continue
            
            # Check distance constraint
            if max_distance and hospital['distance_km'] > max_distance:
                continue
            
            # Calculate score for ranking
            score = self._calculate_doctor_score(doctor, hospital)
            
            suitable_doctors.append({
                'doctor': doctor,
                'hospital': hospital,
                'score': score,
                'specialty_match': doctor['specialty'] in required_specialties
            })
        
        # Sort by score (descending)
        suitable_doctors.sort(key=lambda x: x['score'], reverse=True)
        
        return suitable_doctors
    
    def _get_hospital_by_id(self, hospital_id: int) -> Optional[Dict]:
        """Get hospital by ID"""
        for hospital in self.hospitals:
            if hospital['id'] == hospital_id:
                return hospital
        return None
    
    def _calculate_doctor_score(self, doctor: Dict, hospital: Dict) -> float:
        """
        Calculate doctor score for ranking
        Considers: rating, experience, hospital rating, distance, availability
        """
        # Weights for different factors
        w_doctor_rating = 0.3
        w_experience = 0.2
        w_hospital_rating = 0.2
        w_distance = 0.15
        w_availability = 0.15
        
        # Normalize values to 0-1 range
        doctor_rating_norm = doctor['rating'] / 5.0
        experience_norm = min(doctor['experience_years'] / 25.0, 1.0)
        hospital_rating_norm = hospital['rating'] / 5.0
        distance_norm = 1.0 - min(hospital['distance_km'] / 10.0, 1.0)  # Closer is better
        availability_norm = min(hospital['available_slots'] / 30.0, 1.0)
        
        # Calculate weighted score
        score = (
            w_doctor_rating * doctor_rating_norm +
            w_experience * experience_norm +
            w_hospital_rating * hospital_rating_norm +
            w_distance * distance_norm +
            w_availability * availability_norm
        )
        
        return score
    
    def find_optimal_hospital(self, disease: str, 
                            priority: str = 'balanced') -> Dict:
        """
        Find optimal hospital using search algorithm
        Priority options: 'distance', 'rating', 'availability', 'balanced'
        """
        required_specialties = self.specialty_mapping.get(disease, ['General Medicine'])
        
        suitable_hospitals = []
        
        for hospital in self.hospitals:
            # Check if hospital has required specialty
            has_specialty = any(spec in hospital['specialties'] 
                              for spec in required_specialties)
            
            if not has_specialty:
                continue
            
            # Calculate score based on priority
            if priority == 'distance':
                score = 1.0 / (hospital['distance_km'] + 0.1)  # Avoid division by zero
            elif priority == 'rating':
                score = hospital['rating']
            elif priority == 'availability':
                score = hospital['available_slots']
            else:  # balanced
                score = (
                    0.3 * hospital['rating'] +
                    0.3 * (1.0 / (hospital['distance_km'] + 0.1)) * 5 +
                    0.4 * (hospital['available_slots'] / 30.0) * 5
                )
            
            suitable_hospitals.append({
                'hospital': hospital,
                'score': score,
                'has_specialty': has_specialty
            })
        
        # Sort by score
        suitable_hospitals.sort(key=lambda x: x['score'], reverse=True)
        
        return suitable_hospitals[0] if suitable_hospitals else None
    
    def schedule_appointment(self, doctor_id: int, 
                           preferred_date: str = None,
                           preferred_time: str = None) -> Dict:
        """
        Schedule appointment using planning algorithm
        Implements constraint satisfaction
        """
        # Find doctor
        doctor = None
        for d in self.doctors:
            if d['id'] == doctor_id:
                doctor = d
                break
        
        if not doctor:
            return {'success': False, 'message': 'Doctor not found'}
        
        # Get available dates
        available_dates = self._get_available_dates(doctor)
        
        if not available_dates:
            return {'success': False, 'message': 'No available dates'}
        
        # Select date
        if preferred_date and preferred_date in available_dates:
            selected_date = preferred_date
        else:
            selected_date = available_dates[0]
        
        # Get available time slots
        time_slots = self._get_time_slots(doctor, selected_date)
        
        if not time_slots:
            return {'success': False, 'message': 'No available time slots'}
        
        # Select time
        if preferred_time and preferred_time in time_slots:
            selected_time = preferred_time
        else:
            selected_time = time_slots[0]
        
        # Get hospital info
        hospital = self._get_hospital_by_id(doctor['hospital_id'])
        
        # Create appointment
        appointment = {
            'success': True,
            'appointment_id': self._generate_appointment_id(),
            'doctor': {
                'name': doctor['name'],
                'specialty': doctor['specialty'],
                'rating': doctor['rating']
            },
            'hospital': {
                'name': hospital['name'],
                'location': hospital['location'],
                'distance_km': hospital['distance_km']
            },
            'date': selected_date,
            'time': selected_time,
            'consultation_fee': doctor['consultation_fee'],
            'confirmation_code': self._generate_confirmation_code()
        }
        
        return appointment
    
    def _get_available_dates(self, doctor: Dict, days_ahead: int = 14) -> List[str]:
        """Get available dates for doctor"""
        available_dates = []
        current_date = datetime.now()
        
        for i in range(1, days_ahead + 1):
            check_date = current_date + timedelta(days=i)
            day_name = check_date.strftime('%A')
            
            # Check if doctor is available on this day
            if day_name in doctor['available_days']:
                available_dates.append(check_date.strftime('%Y-%m-%d'))
        
        return available_dates
    
    def _get_time_slots(self, doctor: Dict, date: str) -> List[str]:
        """Get available time slots for a specific date"""
        # Standard time slots (9 AM to 5 PM)
        slots = [
            "09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM",
            "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"
        ]
        
        # In real system, would check actual availability
        # For now, return all slots
        return slots
    
    def _generate_appointment_id(self) -> str:
        """Generate unique appointment ID"""
        import random
        import string
        return 'APT' + ''.join(random.choices(string.digits, k=8))
    
    def _generate_confirmation_code(self) -> str:
        """Generate confirmation code"""
        import random
        import string
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    
    def find_shortest_path_to_hospital(self, start_location: str, 
                                      hospital_id: int) -> List[str]:
        """
        Find shortest path to hospital using graph search
        Simplified version - in real system would use actual map data
        """
        # This is a simplified implementation
        # In real system, would integrate with mapping APIs
        
        hospital = self._get_hospital_by_id(hospital_id)
        if not hospital:
            return []
        
        # Return simple path information
        return [
            f"Start: {start_location}",
            f"Destination: {hospital['name']} ({hospital['location']})",
            f"Distance: {hospital['distance_km']} km",
            f"Estimated time: {int(hospital['distance_km'] * 3)} minutes"
        ]
    
    def optimize_appointment_schedule(self, appointments: List[Dict]) -> List[Dict]:
        """
        Optimize multiple appointments using planning algorithm
        Minimizes total travel distance and time
        """
        if not appointments:
            return []
        
        # Sort appointments by date and time
        sorted_appointments = sorted(
            appointments,
            key=lambda x: (x.get('date', ''), x.get('time', ''))
        )
        
        # Group by date
        by_date = {}
        for apt in sorted_appointments:
            date = apt.get('date', '')
            if date not in by_date:
                by_date[date] = []
            by_date[date].append(apt)
        
        # Optimize each day's appointments
        optimized = []
        for date, day_appointments in by_date.items():
            # Sort by hospital location to minimize travel
            day_appointments.sort(
                key=lambda x: x.get('hospital', {}).get('distance_km', 0)
            )
            optimized.extend(day_appointments)
        
        return optimized
    
    def get_appointment_recommendations(self, disease: str, 
                                       urgency: str,
                                       user_location: str = None) -> Dict:
        """
        Get comprehensive appointment recommendations
        Combines search and planning
        """
        # Find suitable doctors
        suitable_doctors = self.find_suitable_doctors(disease)
        
        if not suitable_doctors:
            return {
                'success': False,
                'message': 'No suitable doctors found for this condition'
            }
        
        # Get top 3 recommendations
        top_recommendations = suitable_doctors[:3]
        
        recommendations = {
            'success': True,
            'disease': disease,
            'urgency': urgency,
            'recommended_doctors': []
        }
        
        for rec in top_recommendations:
            doctor = rec['doctor']
            hospital = rec['hospital']
            
            # Get next available appointment
            available_dates = self._get_available_dates(doctor)
            next_available = available_dates[0] if available_dates else 'Not available'
            
            recommendations['recommended_doctors'].append({
                'doctor_name': doctor['name'],
                'specialty': doctor['specialty'],
                'experience': f"{doctor['experience_years']} years",
                'rating': doctor['rating'],
                'hospital_name': hospital['name'],
                'location': hospital['location'],
                'distance': f"{hospital['distance_km']} km",
                'consultation_fee': f"${doctor['consultation_fee']}",
                'next_available': next_available,
                'available_days': ', '.join(doctor['available_days']),
                'match_score': f"{rec['score']:.2f}"
            })
        
        return recommendations
    
    def format_appointment_details(self, appointment: Dict) -> str:
        """Format appointment details for display"""
        if not appointment.get('success'):
            return f"❌ {appointment.get('message', 'Appointment scheduling failed')}"
        
        output = "\n" + "="*60 + "\n"
        output += "APPOINTMENT SCHEDULED SUCCESSFULLY\n"
        output += "="*60 + "\n\n"
        
        output += f"Appointment ID: {appointment['appointment_id']}\n"
        output += f"Confirmation Code: {appointment['confirmation_code']}\n\n"
        
        output += "Doctor Information:\n"
        output += f"  Name: {appointment['doctor']['name']}\n"
        output += f"  Specialty: {appointment['doctor']['specialty']}\n"
        output += f"  Rating: {appointment['doctor']['rating']}/5.0\n\n"
        
        output += "Hospital Information:\n"
        output += f"  Name: {appointment['hospital']['name']}\n"
        output += f"  Location: {appointment['hospital']['location']}\n"
        output += f"  Distance: {appointment['hospital']['distance_km']} km\n\n"
        
        output += "Appointment Details:\n"
        output += f"  Date: {appointment['date']}\n"
        output += f"  Time: {appointment['time']}\n"
        output += f"  Consultation Fee: ${appointment['consultation_fee']}\n\n"
        
        output += "Important:\n"
        output += "  • Arrive 15 minutes early\n"
        output += "  • Bring valid ID and insurance card\n"
        output += "  • Bring list of current medications\n"
        output += "  • Note your confirmation code\n\n"
        
        output += "="*60 + "\n"
        
        return output


# Global planner instance
planner = AppointmentPlanner()
