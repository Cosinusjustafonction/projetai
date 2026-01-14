import { redirect } from 'next/navigation';

export default function PracticePage() {
    // For now, redirect practice to learn as they are integrated in the gamified view
    redirect('/learn');
}
