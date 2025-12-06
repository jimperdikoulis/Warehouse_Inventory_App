#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <omp.h>

int main(int argc, char **argv) {
    char fn[FILENAME_MAX];
    FILE *fin, *fout;
    double (*pos)[3], (*forces)[3];
    double rij[3], d, d2, d3, ene, cut2=1000.0;
    unsigned i, j, k, nbodies;
    double start_time, end_time;

    // Open input file
    fin = fopen(argv[1], "r");
    if (fin == NULL) {
        perror(argv[1]);
        exit(-1);
    }

    // Read number of bodies
    fscanf(fin, "%u", &nbodies);
    printf("Reading %u bodies\n", nbodies);

    // Allocate memory for positions and forces
    pos = malloc(nbodies * sizeof(*pos));
    forces = calloc(nbodies, sizeof(*forces));

    // Read positions from file
    for(i=0; i<nbodies; i++) {
        fscanf(fin, "%lf %lf %lf", &pos[i][0], &pos[i][1], &pos[i][2]);
    }
    fclose(fin);

    // Start timing
    start_time = omp_get_wtime();
    printf("Calculating......\n");

    // Calculate forces between all pairs of bodies
    // ΠΑΡΑΛΛΗΛΟΠΟΙΗΣΗ: Χρήση OpenMP για παράλληλη εκτέλεση
    ene = 0.0;
    
    // Στρατηγική: Παραλληλοποίηση του εξωτερικού βρόχου
    // - Κάθε thread υπολογίζει δυνάμεις για ένα υποσύνολο των i
    // - Χρήση reduction για το άθροισμα της ενέργειας
    // - Χρήση schedule(runtime) για δυναμική επιλογή scheduling policy
    
    #pragma omp parallel for private(j, k, rij, d, d2, d3) reduction(+:ene) schedule(runtime)
    for(i=0; i<nbodies-1; i++) {
        for(j=i+1; j<nbodies; j++) {
            // Calculate distance vector
            d2 = 0.0;
            for(k=0; k<3; k++) {
                rij[k] = pos[i][k] - pos[j][k];
                d2 += rij[k] * rij[k];
            }

            // Apply cutoff distance
            if (d2 < cut2) {
                d = sqrt(d2);
                d3 = d * d2;
                ene += -1.0/d;

                // Calculate force and update both bodies
                // ΠΡΟΣΟΧΗ: Χρειάζεται atomic για το forces[j] γιατί μπορεί
                // να προσπελαστεί από πολλά threads ταυτόχρονα
                for(k=0; k<3; k++) {
                    double f = rij[k] / d3;
                    forces[i][k] += f;  // Ασφαλές: κάθε thread έχει το δικό του i
                    #pragma omp atomic
                    forces[j][k] -= f;  // Atomic: το j μπορεί να είναι κοινό
                }
            }
        }
    }

    // End timing
    end_time = omp_get_wtime();
    printf("Calculation time %f sec\n", end_time - start_time);

    // Save results
    printf("Saving result......\n");
    fout = fopen("results", "w");
    fprintf(fout, "Energy: %f\n", ene);
    for(i=0; i<nbodies; i++) {
        fprintf(fout, "%e %e %e\n", forces[i][0], forces[i][1], forces[i][2]);
    }
    fclose(fout);

    // Free memory
    free(pos);
    free(forces);

    return 0;
}
